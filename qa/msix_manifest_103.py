"""Build the actual private 1.0.3 MSIX manifest in a disposable QA stage only."""
from pathlib import Path
import sys
from xml.etree import ElementTree as ET
from PIL import Image

F='http://schemas.microsoft.com/appx/manifest/foundation/windows10'
U='http://schemas.microsoft.com/appx/manifest/uap/windows10'
U10='http://schemas.microsoft.com/appx/manifest/uap/windows10/10'
R='http://schemas.microsoft.com/appx/manifest/foundation/windows10/restrictedcapabilities'

def prepare(root, icon):
    root=Path(root).resolve(strict=True)
    if not (root/'MeetingSplit.exe').is_file() or (root/'AppxManifest.xml').exists():
        raise ValueError('Expected a fresh extracted MeetingSplit 1.0.3 directory')
    ET.register_namespace('',F);ET.register_namespace('uap',U)
    ET.register_namespace('uap10',U10);ET.register_namespace('rescap',R)
    pkg=ET.Element(f'{{{F}}}Package',{'IgnorableNamespaces':'uap uap10 rescap'})
    ET.SubElement(pkg,f'{{{F}}}Identity',{'Name':'MeetingSplit.PrivateQA','Publisher':'CN=MeetingSplit-MSIX-Private-QA','Version':'1.0.3.0','ProcessorArchitecture':'x64'})
    props=ET.SubElement(pkg,f'{{{F}}}Properties')
    ET.SubElement(props,f'{{{F}}}DisplayName').text='MeetingSplit Private QA'
    ET.SubElement(props,f'{{{F}}}PublisherDisplayName').text='MeetingSplit QA (not for distribution)'
    ET.SubElement(props,f'{{{F}}}Logo').text='Assets\\StoreLogo.png'
    deps=ET.SubElement(pkg,f'{{{F}}}Dependencies')
    ET.SubElement(deps,f'{{{F}}}TargetDeviceFamily',{'Name':'Windows.Desktop','MinVersion':'10.0.19041.0','MaxVersionTested':'10.0.26100.0'})
    resources=ET.SubElement(pkg,f'{{{F}}}Resources')
    for lang in ('en-us','es-es'):
        ET.SubElement(resources,f'{{{F}}}Resource',{'Language':lang})
    apps=ET.SubElement(pkg,f'{{{F}}}Applications')
    app=ET.SubElement(apps,f'{{{F}}}Application',{'Id':'MeetingSplit','Executable':'MeetingSplit.exe','EntryPoint':'Windows.FullTrustApplication',f'{{{U10}}}RuntimeBehavior':'packagedClassicApp',f'{{{U10}}}TrustLevel':'mediumIL'})
    ET.SubElement(app,f'{{{U}}}VisualElements',{'DisplayName':'MeetingSplit','Description':'Private MSIX compatibility test; not for distribution','BackgroundColor':'#20252B','Square150x150Logo':'Assets\\Square150x150Logo.png','Square44x44Logo':'Assets\\Square44x44Logo.png'})
    caps=ET.SubElement(pkg,f'{{{F}}}Capabilities')
    ET.SubElement(caps,f'{{{R}}}Capability',{'Name':'runFullTrust'})
    (root/'AppxManifest.xml').write_bytes(ET.tostring(pkg,encoding='utf-8',xml_declaration=True))
    assets=root/'Assets';assets.mkdir()
    with Image.open(icon) as original:
        for name,size in [('StoreLogo',50),('Square150x150Logo',150),('Square44x44Logo',44)]:
            original.convert('RGBA').resize((size,size),Image.Resampling.LANCZOS).save(assets/(name+'.png'),format='PNG')

if __name__=='__main__':
    if len(sys.argv)!=3: raise SystemExit('usage: msix_manifest_103.py <stage> <meetingsplit.ico>')
    prepare(sys.argv[1],sys.argv[2])
