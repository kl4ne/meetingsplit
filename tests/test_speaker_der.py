import pytest
from qa.speaker_der import score_der


def t(a,b,s):
    return {'start':a,'end':b,'speaker':s}


def test_permutation_is_not_error():
    r=[t(0,3,'A'),t(3,5,'B'),t(5,7,'A')]
    h=[t(0,3,'X'),t(3,5,'Y'),t(5,7,'X')]
    x=score_der(r,h,7)
    assert x['der']==0 and x['mapping']=={'A':'X','B':'Y'}


def test_miss_false_alarm_and_confusion():
    r=[t(1,5,'A'),t(5,9,'B')]
    h=[t(0,1,'X'),t(2,6,'X'),t(6,9,'Y')]
    x=score_der(r,h,10)
    assert x['missed_seconds']==1
    assert x['false_alarm_seconds']==1
    assert x['confusion_seconds']==1
    assert x['der']==pytest.approx(3/8)


def test_overlap_counted_as_speaker_time():
    r=[t(0,4,'A'),t(2,4,'B')]
    x=score_der(r,[t(0,4,'X')],4)
    assert x['reference_speaker_seconds']==6
    assert x['missed_seconds']==2 and x['der']==pytest.approx(2/6)
    assert score_der(r,[t(0,4,'X'),t(2,4,'Y')],4)['der']==0


def test_duplicate_same_label_is_unioned():
    r=[t(0,4,'A'),t(1,3,'A')]
    assert score_der(r,[t(0,4,'X')],4)['der']==0


def test_merge_speakers_and_fragmentation():
    r=[t(0,3,'A'),t(3,6,'B')]
    assert score_der(r,[t(0,6,'X')],6)['der']==.5
    assert score_der([t(0,6,'A')],[t(0,3,'X'),t(3,6,'Y')],6)['der']==.5


def test_no_hypothesis_and_false_alarm_can_exceed_one():
    assert score_der([t(0,1,'A')],[],5)['der']==1
    assert score_der([t(0,1,'A')],[t(0,5,'X')],5)['der']==4


@pytest.mark.parametrize('bad',[t(-1,2,'X'),t(1,1,'X'),t(0,6,'X'),t(0,1,''),t(0,float('nan'),'X')])
def test_reject_invalid_intervals(bad):
    with pytest.raises(ValueError):
        score_der([t(0,1,'A')],[bad],5)


def test_empty_reference_is_undefined():
    with pytest.raises(ValueError):
        score_der([],[],5)


def test_large_label_count_rejected():
    with pytest.raises(ValueError):
        score_der([t(0,1,'A')],[t(0,1,str(i)) for i in range(13)],1)
