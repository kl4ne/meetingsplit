"""QA-only manifest and synthetic assets for MSIX schema feasibility.

Not an app packaging tool: fixed dummy identity, no Store identity or signing,
no actual MeetingSplit payload, no install or upload.
"""
from pathlib import Path
import struct
import zlib
from xml.etree import ElementTree as ET

F = 'http://schemas.microsoft.com/appx/manifest/foundation/windows10'
U = 'http://schemas.microsoft.com/appx/manifest/uap/windows10'
U10 = 'http://schemas.microsoft.com/appx/manifest/uap/windows10/10'
R = 'http://schemas.microsoft.com/appx/manifest/foundation/windows10/restrictedcapabilities'

def manifest():
    for prefix, uri in (('', F), ('uap', U), ('uap10', U10), ('rescap', R)):
        ET.register_namespace(prefix, uri)
    root = ET.Element(f'{{{F}}}Package', IgnorableNamespaces='uap uap10 rescap')
    def add(parent, ns, tag, attrs=None, text=None):
        element = ET.SubElement(parent, f'{{{ns}}}{tag}', attrs or {})
        element.text = text
        return element
    add(root,F,'Identity',dict(Name='MeetingSplit.Feasibility.QA',
        Publisher='CN=MeetingSplit-QA-NotForDistribution',Version='1.0.2.0',
        ProcessorArchitecture='x64'))
    properties=add(root,F,'Properties')
    add(properties,F,'DisplayName',text='MeetingSplit QA')
    add(properties,F,'PublisherDisplayName',text='QA only')
    add(properties,F,'Logo',text='Assets\\StoreLogo.png')
    dependencies=add(root,F,'Dependencies')
    add(dependencies,F,'TargetDeviceFamily',dict(Name='Windows.Desktop',
        MinVersion='10.0.19041.0',MaxVersionTested='10.0.26100.0'))
    resources=add(root,F,'Resources')
    for lang in ('en-us','es-es'):
        add(resources,F,'Resource',dict(Language=lang))
    apps=add(root,F,'Applications')
    app=add(apps,F,'Application',{'Id':'MeetingSplitQA','Executable':'MeetingSplitQA.exe',
        'EntryPoint':'Windows.FullTrustApplication',f'{{{U10}}}RuntimeBehavior':'packagedClassicApp',
        f'{{{U10}}}TrustLevel':'mediumIL'})
    add(app,U,'VisualElements',dict(DisplayName='MeetingSplit QA',Description='Synthetic QA fixture',
        BackgroundColor='transparent',Square150x150Logo='Assets\\Square150x150Logo.png',
        Square44x44Logo='Assets\\Square44x44Logo.png'))
    caps=add(root,F,'Capabilities')
    add(caps,R,'Capability',dict(Name='runFullTrust'))
    return ET.tostring(root,encoding='utf-8',xml_declaration=True)


def png(size):
    """Opaque synthetic PNG, no production logo assets."""
    def chunk(name,data):
        return struct.pack('>I',len(data))+name+data+struct.pack('>I',zlib.crc32(name+data)&0xffffffff)
    raw=(b'\0'+bytes((30,50,70,255))*size)*size
    return b'\x89PNG\r\n\x1a\n'+chunk(b'IHDR',struct.pack('>IIBBBBB',size,size,8,6,0,0,0))+chunk(b'IDAT',zlib.compress(raw))+chunk(b'IEND',b'')


def prepare(root):
    root=Path(root)
    root.mkdir(exist_ok=False)
    assets=root/'Assets'
    assets.mkdir()
    (root/'AppxManifest.xml').write_bytes(manifest())
    for name,size in [('StoreLogo',50),('Square150x150Logo',150),('Square44x44Logo',44)]:
        (assets/(name+'.png')).write_bytes(png(size))


if __name__=='__main__':
    import argparse
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('fixture_directory')
    prepare(p.parse_args().fixture_directory)
