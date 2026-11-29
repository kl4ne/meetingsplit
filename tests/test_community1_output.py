from types import SimpleNamespace
import pytest
from qa.community1_output import normalize_output


class Annotation:
    def __init__(self, rows):
        self.rows = rows
    def itertracks(self, *, yield_label):
        assert yield_label
        for a,b,label in self.rows:
            yield SimpleNamespace(start=a,end=b), None, label


def output(regular, exclusive):
    return SimpleNamespace(speaker_diarization=Annotation(regular),
                           exclusive_speaker_diarization=Annotation(exclusive))


def test_overlap_preserved_and_labels_consistent():
    data=normalize_output(output([(2,4,'B'),(0,3,'A'),(5,6,'A')],
                                 [(0,2,'A'),(2,4,'B'),(5,6,'A')]),6)
    assert data['speaker_count']==2
    assert [r['speaker'] for r in data['overlap_aware']]==['Speaker 1','Speaker 2','Speaker 1']
    assert data['overlap_aware'][0]['end']==3
    assert data['exclusive'][0]['end']==2
    assert data['exclusive'][1]['speaker']=='Speaker 2'


@pytest.mark.parametrize('regular,exclusive', [
    ([(0,7,'A')],[]), ([(0,2,'A')],[(0,1,'B')]),
    ([(0,4,'A'),(1,3,'B')],[(0,3,'A'),(2,3,'B')]),
    ([(0,float('nan'),'A')],[]), ([(0,1,'')],[]),
])
def test_invalid_output_rejected(regular,exclusive):
    with pytest.raises(ValueError):
        normalize_output(output(regular,exclusive),6)
