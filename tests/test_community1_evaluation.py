import pytest
from qa.community1_evaluation import evaluate


def turn(a,b,s):
    return {'start':a,'end':b,'speaker':s}


REFERENCE=[turn(0,4,'A'),turn(2,4,'B')]


def result(rows):
    return dict(overlap_aware=rows, exclusive=[turn(0,4,'X')],
                duration_seconds=4, speaker_count=len({r['speaker'] for r in rows}))


def test_overlap_aware_not_exclusive():
    report=evaluate(REFERENCE,result([turn(0,4,'X'),turn(2,4,'Y')]),
                    duration=4,process_seconds=2,peak_ram_bytes=100)
    assert report['score']['der']==0
    assert report['provisional_gate_pass']
    assert report['release_allowed'] is False


def test_merged_speakers_rejected():
    report=evaluate(REFERENCE,result([turn(0,4,'X')]),duration=4,
                    process_seconds=2,peak_ram_bytes=100)
    assert report['score']['der']==pytest.approx(2/6)
    assert not report['checks']['speaker_count']
    assert not report['provisional_gate_pass']


@pytest.mark.parametrize('seconds,ram',[(5,100),(2,3*1024**3)])
def test_resource_gate(seconds,ram):
    report=evaluate(REFERENCE,result(REFERENCE),duration=4,
                    process_seconds=seconds,peak_ram_bytes=ram)
    assert not report['provisional_gate_pass']


@pytest.mark.parametrize('seconds,ram',[(0,100),(float('nan'),100),(2,0),(True,100)])
def test_bad_measurements(seconds,ram):
    with pytest.raises(ValueError):
        evaluate(REFERENCE,result(REFERENCE),duration=4,
                 process_seconds=seconds,peak_ram_bytes=ram)
