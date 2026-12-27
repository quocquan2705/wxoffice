using System;
using System.Diagnostics;
using System.IO;
using System.Runtime.InteropServices;
using System.Threading;

class WXOfficeLauncher {
    const uint WM_SETICON = 0x0080;
    const uint WM_GETICON = 0x007F;
    const uint IMAGE_ICON = 1;
    const uint LR_LOADFROMFILE = 0x0010;

    delegate bool EnumWinProc(IntPtr hWnd, IntPtr lParam);
    [DllImport("user32.dll")] static extern bool EnumWindows(EnumWinProc lpEnumFunc, IntPtr lParam);
    [DllImport("user32.dll")] static extern uint GetWindowThreadProcessId(IntPtr hWnd, out uint lpdwProcessId);
    [DllImport("user32.dll")] static extern bool IsWindowVisible(IntPtr hWnd);
    [DllImport("user32.dll")] static extern IntPtr SendMessage(IntPtr hWnd, uint Msg, IntPtr wParam, IntPtr lParam);
    [DllImport("user32.dll", CharSet = CharSet.Unicode)]
    static extern IntPtr LoadImage(IntPtr hInst, string lpszName, uint uType, int cxDesired, int cyDesired, uint fuLoad);

    static void Main(string[] args) {
        string dir = AppDomain.CurrentDomain.BaseDirectory;
        string targetExe = Path.Combine(dir, "DesktopEditors.exe");
        string icoPath = Path.Combine(dir, "wxoffice.ico");
        if (!File.Exists(targetExe)) return;

        IntPtr hBig = File.Exists(icoPath) ? LoadImage(IntPtr.Zero, icoPath, IMAGE_ICON, 48, 48, LR_LOADFROMFILE) : IntPtr.Zero;
        IntPtr hSml = File.Exists(icoPath) ? LoadImage(IntPtr.Zero, icoPath, IMAGE_ICON, 16, 16, LR_LOADFROMFILE) : IntPtr.Zero;

        string argStr = "";
        foreach (string a in args) argStr += (argStr.Length > 0 ? " " : "") + "\"" + a + "\"";

        var psi = new ProcessStartInfo(targetExe, argStr) { WorkingDirectory = dir, UseShellExecute = false };
        Process.Start(psi);

        if (hBig == IntPtr.Zero && hSml == IntPtr.Zero) return;

        // Keep enforcing WXOffice Taskbar icon while editors.exe is alive (Qt resets WM_SETICON on tab switches)
        int missCount = 0;
        for (int tick = 0; tick < 100000; tick++) {
            Thread.Sleep(tick < 20 ? 250 : 1200);
            var procs = Process.GetProcessesByName("editors");
            if (procs.Length == 0) {
                if (tick > 20 && ++missCount >= 3) break;
                continue;
            }
            missCount = 0;
            foreach (var p in procs) {
                uint targetPid = (uint)p.Id;
                EnumWindows((hwnd, lp) => {
                    uint pid;
                    GetWindowThreadProcessId(hwnd, out pid);
                    if (pid == targetPid && IsWindowVisible(hwnd)) {
                        if (hBig != IntPtr.Zero && SendMessage(hwnd, WM_GETICON, (IntPtr)1, IntPtr.Zero) != hBig)
                            SendMessage(hwnd, WM_SETICON, (IntPtr)1, hBig);
                        if (hSml != IntPtr.Zero && SendMessage(hwnd, WM_GETICON, IntPtr.Zero, IntPtr.Zero) != hSml)
                            SendMessage(hwnd, WM_SETICON, IntPtr.Zero, hSml);
                    }
                    return true;
                }, IntPtr.Zero);
            }
        }
    }
}
