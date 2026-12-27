param(
    [Parameter(Mandatory=$true)][string]$ExePath,
    [Parameter(Mandatory=$true)][string]$IcoPath
)
$ErrorActionPreference = "Stop"

Add-Type -TypeDefinition @"
using System;
using System.Collections.Generic;
using System.IO;
using System.Runtime.InteropServices;

public class AllIconReplacer {
    const int RT_ICON = 3;
    const int RT_GROUP_ICON = 14;
    const uint LOAD_LIBRARY_AS_DATAFILE = 0x00000002;

    delegate bool EnumResNameProc(IntPtr hModule, IntPtr lpszType, IntPtr lpszName, IntPtr lParam);

    [DllImport("kernel32.dll", SetLastError = true, CharSet = CharSet.Unicode)]
    static extern IntPtr LoadLibraryEx(string lpFileName, IntPtr hFile, uint dwFlags);
    [DllImport("kernel32.dll", SetLastError = true)]
    static extern bool FreeLibrary(IntPtr hModule);
    [DllImport("kernel32.dll", SetLastError = true, CharSet = CharSet.Unicode)]
    static extern bool EnumResourceNames(IntPtr hModule, IntPtr lpszType, EnumResNameProc lpEnumFunc, IntPtr lParam);
    [DllImport("kernel32.dll", SetLastError = true, CharSet = CharSet.Unicode)]
    static extern IntPtr BeginUpdateResource(string pFileName, bool bDeleteExistingResources);
    [DllImport("kernel32.dll", SetLastError = true, CharSet = CharSet.Unicode)]
    static extern bool UpdateResource(IntPtr hUpdate, IntPtr lpType, IntPtr lpName, ushort wLanguage, byte[] lpData, uint cbData);
    [DllImport("kernel32.dll", SetLastError = true)]
    static extern bool EndUpdateResource(IntPtr hUpdate, bool fDiscard);

    public static int ReplaceAll(string exePath, string icoPath) {
        byte[] ico = File.ReadAllBytes(icoPath);
        int count = BitConverter.ToUInt16(ico, 4);
        var images = new List<byte[]>();
        using (var grpMs = new MemoryStream())
        using (var bw = new BinaryWriter(grpMs)) {
            bw.Write((ushort)0);
            bw.Write((ushort)1);
            bw.Write((ushort)count);
            for (int i = 0; i < count; i++) {
                int o = 6 + i * 16;
                bw.Write(ico[o]); bw.Write(ico[o+1]); bw.Write(ico[o+2]); bw.Write(ico[o+3]);
                bw.Write(BitConverter.ToUInt16(ico, o + 4));
                bw.Write(BitConverter.ToUInt16(ico, o + 6));
                int sz = BitConverter.ToInt32(ico, o + 8);
                int imgOff = BitConverter.ToInt32(ico, o + 12);
                bw.Write((uint)sz);
                bw.Write((ushort)(500 + i)); // fresh non-colliding RT_ICON IDs
                byte[] img = new byte[sz];
                Array.Copy(ico, imgOff, img, 0, sz);
                images.Add(img);
            }
            byte[] grpBytes = grpMs.ToArray();

            var groupNames = new List<IntPtr>();
            var strNames = new List<string>();
            IntPtr hMod = LoadLibraryEx(exePath, IntPtr.Zero, LOAD_LIBRARY_AS_DATAFILE);
            if (hMod == IntPtr.Zero) throw new Exception("LoadLibraryEx failed on " + exePath);
            try {
                EnumResourceNames(hMod, (IntPtr)RT_GROUP_ICON, (m, t, name, lp) => {
                    if ((long)name < 0x10000) groupNames.Add(name);
                    else strNames.Add(Marshal.PtrToStringUni(name));
                    return true;
                }, IntPtr.Zero);
            } finally {
                FreeLibrary(hMod);
            }

            IntPtr hUpd = BeginUpdateResource(exePath, false);
            if (hUpd == IntPtr.Zero) throw new Exception("BeginUpdateResource failed on " + exePath);
            for (int i = 0; i < images.Count; i++) {
                UpdateResource(hUpd, (IntPtr)RT_ICON, (IntPtr)(500 + i), 0, images[i], (uint)images[i].Length);
            }
            int updated = 0;
            foreach (var id in groupNames) {
                UpdateResource(hUpd, (IntPtr)RT_GROUP_ICON, id, 0, grpBytes, (uint)grpBytes.Length);
                updated++;
            }
            foreach (var s in strNames) {
                IntPtr pStr = Marshal.StringToHGlobalUni(s);
                try {
                    UpdateResource(hUpd, (IntPtr)RT_GROUP_ICON, pStr, 0, grpBytes, (uint)grpBytes.Length);
                    updated++;
                } finally { Marshal.FreeHGlobal(pStr); }
            }
            if (!EndUpdateResource(hUpd, false)) throw new Exception("EndUpdateResource failed");
            return updated;
        }
    }
}
"@

$n = [AllIconReplacer]::ReplaceAll((Resolve-Path $ExePath).Path, (Resolve-Path $IcoPath).Path)
Write-Output "Replaced $n RT_GROUP_ICON resource(s) in $ExePath"
