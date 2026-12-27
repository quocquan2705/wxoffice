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

public class AllIconReplacer2 {
    const int RT_ICON = 3;
    const int RT_GROUP_ICON = 14;
    const uint LOAD_LIBRARY_AS_DATAFILE = 0x00000002;

    delegate bool EnumResNameProc(IntPtr hModule, IntPtr lpszType, IntPtr lpszName, IntPtr lParam);
    delegate bool EnumResLangProc(IntPtr hModule, IntPtr lpszType, IntPtr lpszName, ushort wIDLanguage, IntPtr lParam);

    [DllImport("kernel32.dll", SetLastError = true, CharSet = CharSet.Unicode)]
    static extern IntPtr LoadLibraryEx(string lpFileName, IntPtr hFile, uint dwFlags);
    [DllImport("kernel32.dll", SetLastError = true)]
    static extern bool FreeLibrary(IntPtr hModule);
    [DllImport("kernel32.dll", SetLastError = true, CharSet = CharSet.Unicode)]
    static extern bool EnumResourceNames(IntPtr hModule, IntPtr lpszType, EnumResNameProc lpEnumFunc, IntPtr lParam);
    [DllImport("kernel32.dll", SetLastError = true, CharSet = CharSet.Unicode)]
    static extern bool EnumResourceLanguages(IntPtr hModule, IntPtr lpszType, IntPtr lpName, EnumResLangProc lpEnumFunc, IntPtr lParam);
    [DllImport("kernel32.dll", SetLastError = true, CharSet = CharSet.Unicode)]
    static extern IntPtr BeginUpdateResource(string pFileName, bool bDeleteExistingResources);
    [DllImport("kernel32.dll", SetLastError = true, CharSet = CharSet.Unicode)]
    static extern bool UpdateResource(IntPtr hUpdate, IntPtr lpType, IntPtr lpName, ushort wLanguage, byte[] lpData, uint cbData);
    [DllImport("kernel32.dll", SetLastError = true)]
    static extern bool EndUpdateResource(IntPtr hUpdate, bool fDiscard);

    static List<Tuple<IntPtr, string, ushort>> EnumAll(IntPtr hMod, int type) {
        var list = new List<Tuple<IntPtr, string, ushort>>();
        EnumResourceNames(hMod, (IntPtr)type, (m, t, name, lp) => {
            string sName = (long)name < 0x10000 ? null : Marshal.PtrToStringUni(name);
            EnumResourceLanguages(m, t, name, (m2, t2, n2, lang, lp2) => {
                list.Add(Tuple.Create(sName == null ? name : IntPtr.Zero, sName, lang));
                return true;
            }, IntPtr.Zero);
            return true;
        }, IntPtr.Zero);
        return list;
    }

    public static int ReplaceAll(string exePath, string icoPath) {
        byte[] ico = File.ReadAllBytes(icoPath);
        int count = BitConverter.ToUInt16(ico, 4);
        var images = new List<byte[]>();
        using (var grpMs = new MemoryStream())
        using (var bw = new BinaryWriter(grpMs)) {
            bw.Write((ushort)0); bw.Write((ushort)1); bw.Write((ushort)count);
            for (int i = 0; i < count; i++) {
                int o = 6 + i * 16;
                bw.Write(ico[o]); bw.Write(ico[o+1]); bw.Write(ico[o+2]); bw.Write(ico[o+3]);
                bw.Write(BitConverter.ToUInt16(ico, o + 4));
                bw.Write(BitConverter.ToUInt16(ico, o + 6));
                int sz = BitConverter.ToInt32(ico, o + 8);
                int imgOff = BitConverter.ToInt32(ico, o + 12);
                bw.Write((uint)sz);
                bw.Write((ushort)(1 + i));
                byte[] img = new byte[sz];
                Array.Copy(ico, imgOff, img, 0, sz);
                images.Add(img);
            }
            byte[] grpBytes = grpMs.ToArray();

            List<Tuple<IntPtr, string, ushort>> oldIcons, oldGroups;
            IntPtr hMod = LoadLibraryEx(exePath, IntPtr.Zero, LOAD_LIBRARY_AS_DATAFILE);
            if (hMod == IntPtr.Zero) throw new Exception("LoadLibraryEx failed");
            try {
                oldIcons = EnumAll(hMod, RT_ICON);
                oldGroups = EnumAll(hMod, RT_GROUP_ICON);
            } finally { FreeLibrary(hMod); }

            IntPtr hUpd = BeginUpdateResource(exePath, false);
            if (hUpd == IntPtr.Zero) throw new Exception("BeginUpdateResource failed");

            // 1. Delete EVERY existing RT_ICON (all languages!) so zero old 3-layer icons remain
            foreach (var it in oldIcons) {
                IntPtr pName = it.Item2 != null ? Marshal.StringToHGlobalUni(it.Item2) : it.Item1;
                try { UpdateResource(hUpd, (IntPtr)RT_ICON, pName, it.Item3, null, 0); }
                finally { if (it.Item2 != null) Marshal.FreeHGlobal(pName); }
            }

            // 2. Write our new WXOffice RT_ICON entries for every language found in oldGroups (plus 1033 & 0)
            var langs = new HashSet<ushort> { 0, 1033 };
            foreach (var g in oldGroups) langs.Add(g.Item3);
            foreach (var lang in langs) {
                for (int i = 0; i < images.Count; i++) {
                    UpdateResource(hUpd, (IntPtr)RT_ICON, (IntPtr)(1 + i), lang, images[i], (uint)images[i].Length);
                }
            }

            // 3. Overwrite EVERY existing (groupName, lang) with our WXOffice group
            int updated = 0;
            foreach (var g in oldGroups) {
                IntPtr pName = g.Item2 != null ? Marshal.StringToHGlobalUni(g.Item2) : g.Item1;
                try {
                    UpdateResource(hUpd, (IntPtr)RT_GROUP_ICON, pName, g.Item3, grpBytes, (uint)grpBytes.Length);
                    updated++;
                } finally { if (g.Item2 != null) Marshal.FreeHGlobal(pName); }
            }

            if (!EndUpdateResource(hUpd, false)) throw new Exception("EndUpdateResource failed");
            return updated;
        }
    }
}
"@

$n = [AllIconReplacer2]::ReplaceAll((Resolve-Path $ExePath).Path, (Resolve-Path $IcoPath).Path)
Write-Output "Replaced $n (group,lang) icon resource(s) and purged all legacy RT_ICONs in $ExePath"
