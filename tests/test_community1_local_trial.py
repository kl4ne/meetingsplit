"""Local QA input guards; no model weights or inference."""
import hashlib
import json
import wave

import pytest
from qa.community1_local_trial import checked_json, digest, load_audio, verify_model


def make_model(tmp_path):
    root=tmp_path/'model'
    root.mkdir()
    (root/'config.yaml').write_text('synthetic config',encoding='utf-8')
    (root/'weights.bin').write_bytes(b'not a model')
    receipt={'model':'pyannote/speaker-diarization-community-1','revision':'a'*40,
             'files':{p.name:digest(p) for p in root.iterdir()}}
    path=tmp_path/'receipt.json'
    path.write_text(json.dumps(receipt),encoding='utf-8')
    return root,path


def test_exact_model_manifest(tmp_path):
    root,receipt=make_model(tmp_path)
    assert verify_model(root,receipt,digest(receipt))==(root,'a'*40)


@pytest.mark.parametrize('change',['modified','extra','missing','traversal','revision'])
def test_model_mismatch_rejected(tmp_path,change):
    root,receipt=make_model(tmp_path)
    if change=='modified':
        (root/'weights.bin').write_bytes(b'changed')
    elif change=='extra':
        (root/'extra').touch()
    elif change=='missing':
        (root/'weights.bin').unlink()
    else:
        data=json.loads(receipt.read_text(encoding='utf-8'))
        if change=='traversal':
            data['files']['../receipt.json']=digest(receipt)
        else:
            data['revision']='main'
        receipt.write_text(json.dumps(data),encoding='utf-8')
    with pytest.raises((ValueError,OSError)):
        verify_model(root,receipt,digest(receipt))


def test_bad_json_hash_and_duplicate(tmp_path):
    path=tmp_path/'input.json'
    path.write_bytes(b'{"a":1,"a":2}')
    for expected in ('f'*64,digest(path)):
        with pytest.raises(ValueError):
            checked_json(path,expected)


@pytest.mark.parametrize('channels,rate,frames',[(1,16000,1600),(2,16000,1600),(1,8000,1600),(1,16000,0)])
def test_bounded_pcm(tmp_path,channels,rate,frames):
    path=tmp_path/'fixture.wav'
    with wave.open(str(path),'wb') as w:
        w.setnchannels(channels)
        w.setsampwidth(2)
        w.setframerate(rate)
        w.writeframes(b'\0'*(frames*2*channels))
    if channels==1 and rate==16000 and frames:
        samples,duration=load_audio(path,digest(path))
        assert len(samples)==1600 and duration==0.1
        with pytest.raises(ValueError):
            load_audio(path,'f'*64)
    else:
        with pytest.raises(ValueError):
            load_audio(path,digest(path))



def test_outbound_guard_blocks_connect_and_datagrams_but_allows_resolution():
    from qa.community1_local_trial import deny_outbound_socket
    for event in ('socket.connect','socket.sendto','socket.sendmsg'):
        with pytest.raises(RuntimeError,match='outbound socket operation prohibited'):
            deny_outbound_socket(event,None)
    # Name resolution alone is not an established network connection; Windows
    # Firewall remains the OS-level outbound boundary for the QA process.
    for event in ('socket.getaddrinfo','socket.gethostbyname','socket.getnameinfo'):
        deny_outbound_socket(event,None)
