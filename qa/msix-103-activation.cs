using System;
using System.IO;
using System.Runtime.InteropServices;
using System.Text;

internal static class MsixQaActivator
{
    [ComImport, Guid("2e941141-7f97-4756-ba1d-9decde894a3d"),
     InterfaceType(ComInterfaceType.InterfaceIsIUnknown)]
    private interface IApplicationActivationManager
    {
        [PreserveSig] int ActivateApplication(
            [MarshalAs(UnmanagedType.LPWStr)] string appUserModelId,
            [MarshalAs(UnmanagedType.LPWStr)] string arguments,
            int options, out uint processId);
    }

    private static string Quote(string value)
    {
        var b=new StringBuilder("\"");
        int slashes=0;
        foreach(char c in value)
        {
            if(c=='\\') { slashes++; continue; }
            if(c=='"') { b.Append('\\',slashes*2+1); b.Append('"'); slashes=0; continue; }
            b.Append('\\',slashes); slashes=0; b.Append(c);
        }
        b.Append('\\',slashes*2); b.Append('"');
        return b.ToString();
    }

    private static int Main(string[] args)
    {
        if(args.Length!=4 || (args[1]!="self-check" && args[1]!="ui-qa")) return 2;
        try
        {
            var cls=Type.GetTypeFromCLSID(new Guid("45BA127D-10A8-46EA-8AB7-56EA9078943C"));
            var manager=(IApplicationActivationManager)Activator.CreateInstance(cls);
            string flag=args[1]=="self-check" ? "--self-check " : "--ui-qa ";
            uint pid;
            int hr=manager.ActivateApplication(args[0],flag+Quote(args[2]),0,out pid);
            Marshal.ThrowExceptionForHR(hr);
            File.WriteAllText(args[3],pid.ToString());
            Console.WriteLine("Activated package process "+pid);
            return 0;
        }
        catch(Exception e)
        {
            Console.Error.WriteLine(e.GetType().Name+": "+e.Message);
            return 1;
        }
    }
}
