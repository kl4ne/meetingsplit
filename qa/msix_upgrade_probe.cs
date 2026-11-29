// Synthetic packaged-desktop probe, not MeetingSplit. No network or actual data.
using System;
using System.Diagnostics;
using System.IO;
using System.Runtime.InteropServices;
using System.Text;
using Microsoft.Win32;

internal static class Probe
{
    [DllImport("kernel32.dll", CharSet=CharSet.Unicode)]
    private static extern int GetCurrentPackageFullName(ref int length, StringBuilder name);

    [ComImport, Guid("2e941141-7f97-4756-ba1d-9decde894a3d"),
     InterfaceType(ComInterfaceType.InterfaceIsIUnknown)]
    private interface IActivation
    {
        [PreserveSig] int ActivateApplication(
            [MarshalAs(UnmanagedType.LPWStr)] string id,
            [MarshalAs(UnmanagedType.LPWStr)] string args, int options, out uint pid);
    }

    private static string PackageName()
    {
        int n=0;
        int rc=GetCurrentPackageFullName(ref n,null);
        if (rc!=122 || n<=0) throw new InvalidOperationException("Package identity absent: "+rc);
        var s=new StringBuilder(n);
        rc=GetCurrentPackageFullName(ref n,s);
        if (rc!=0) throw new InvalidOperationException("Package identity query failed: "+rc);
        return s.ToString();
    }

    private static string SafeRoot(string value)
    {
        string root=Path.GetFullPath(value);
        if (!Path.GetFileName(root).StartsWith("msix-runtime-",StringComparison.Ordinal) ||
            !File.Exists(Path.Combine(root,"qa-sentinel.txt")))
            throw new InvalidOperationException("Expected synthetic QA root");
        return root;
    }

    [STAThread]
    private static int Main(string[] args)
    {
        if (args.Length==4 && args[0]=="activate")
        {
            var cls=Type.GetTypeFromCLSID(new Guid("45BA127D-10A8-46EA-8AB7-56EA9078943C"));
            var manager=(IActivation)Activator.CreateInstance(cls);
            uint pid;
            if (args[3]!="seed" && args[3]!="verify") return 2;
            int hr=manager.ActivateApplication(args[1],args[3]+" \""+SafeRoot(args[2])+"\"",0,out pid);
            Marshal.ThrowExceptionForHR(hr);
            Console.WriteLine("Activated PID "+pid);
            try { using(var p=Process.GetProcessById((int)pid)) { if(!p.WaitForExit(30000)) throw new Exception("Probe exit timeout"); } } catch(ArgumentException) {}
            return 0;
        }
        if (args.Length!=2) return 2;
        string dir=SafeRoot(args[1]);
        if (args[0]=="child")
        {
            File.WriteAllText(Path.Combine(dir,"child.txt"),PackageName());
            return 0;
        }
        if (args[0]!="seed" && args[0]!="verify") return 2;
        try
        {
            string name=PackageName();
            string exe=Process.GetCurrentProcess().MainModule.FileName;
            string data=Path.Combine(dir,"external-data.txt");
            const string keyPath=@"Software\MeetingSplit.Feasibility.QA";
            if(args[0]=="seed")
            {
                using(var stream=new FileStream(data,FileMode.CreateNew))
                using(var writer=new StreamWriter(stream)) writer.Write("preserve this synthetic data");
                using(var key=Registry.CurrentUser.CreateSubKey(keyPath))
                    key.SetValue("Synthetic","persist-through-upgrade");
            }
            else
            {
                if(File.ReadAllText(data)!="preserve this synthetic data")
                    throw new Exception("External data changed before upgrade check");
                using(var key=Registry.CurrentUser.OpenSubKey(keyPath))
                    if(key==null || (string)key.GetValue("Synthetic")!="persist-through-upgrade")
                        throw new Exception("Registry state missing after upgrade");
            }
            var child=Process.Start(new ProcessStartInfo(exe,"child \""+dir+"\"") {UseShellExecute=false});
            if (child==null || !child.WaitForExit(15000))
            {
                if(child!=null) child.Kill();
                throw new Exception("Child process timeout");
            }
            if (child.ExitCode!=0 || File.ReadAllText(Path.Combine(dir,"child.txt"))!=name)
                throw new Exception("Child package identity mismatch");
            File.WriteAllText(Path.Combine(dir,"result.txt"),"PASS\n"+name+"\nexternal data, HKCU, child identity");
            return 0;
        }
        catch(Exception e)
        {
            File.WriteAllText(Path.Combine(dir,"result.txt"),"FAIL\n"+e.GetType().Name+": "+e.Message);
            return 1;
        }
    }
}
