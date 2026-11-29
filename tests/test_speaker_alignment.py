"""Synthetic tests for the pure alignment contract. No model or audio required."""
from copy import deepcopy
import math

import pytest

from engine.speaker_alignment import align_speakers


def row(start, end, text, part=1):
    return {'start': start, 'end': end, 'text': text, 'part': part}


def turn(start, end, speaker):
    return {'start': start, 'end': end, 'speaker': speaker}


def test_global_label_continuity_and_original_order():
    rows = [row(18, 19, 'Gracias.', 3), row(1, 3, 'Buenos días.'),
            row(7, 8, 'Good morning.', 2)]
    turns = [turn(17, 20, 'A'), turn(6, 10, 'B'), turn(0, 5, 'A')]
    before = deepcopy(rows)
    result = align_speakers(rows, turns)
    assert result['speaker_count'] == 2
    assert [r['speaker'] for r in result['rows']] == ['SPEAKER_01', 'SPEAKER_01', 'SPEAKER_02']
    assert [r['source_index'] for r in result['rows']] == [0, 1, 2]
    assert [r['row'] for r in result['rows']] == before == rows
    result['rows'][0]['row']['text'] = 'edited'
    assert rows == before


def test_sequential_speakers_do_not_force_a_label():
    r = align_speakers([row(0, 10, 'Two speakers, one transcript row')],
                       [turn(0, 6, 'A'), turn(6, 10, 'B')])['rows'][0]
    assert r['status'] == 'mixed' and r['speaker'] is None
    assert r['coverage'] == 1 and r['overlap'] == 0
    assert [c['coverage'] for c in r['candidates']] == pytest.approx([.6, .4])


def test_overlap_is_not_a_single_assignment():
    r = align_speakers([row(0, 10, 'Overlapping speech')],
                       [turn(0, 10, 'A'), turn(3, 5, 'B')])['rows'][0]
    assert r['status'] == 'overlap' and r['speaker'] is None
    assert r['coverage'] == 1 and r['overlap'] == pytest.approx(.2)


def test_same_speaker_fragments_are_unioned_not_counted_twice():
    r = align_speakers([row(0, 10, 'One speaker')],
                       [turn(0, 5, 'A'), turn(1, 5, 'A'), turn(4, 8, 'A')])['rows'][0]
    assert r['status'] == 'assigned' and r['speaker'] == 'SPEAKER_01'
    assert r['coverage'] == pytest.approx(.8)
    assert r['overlap'] == 0


def test_silence_partial_coverage_and_empty_timeline():
    rows = [row(0, 10, 'Partly covered'), row(12, 14, 'No turn')]
    a, b = align_speakers(rows, [turn(0, 3, 'A')])['rows']
    assert a['status'] == 'partial' and a['speaker'] is None
    assert a['coverage'] == pytest.approx(.3)
    assert b['status'] == 'unknown' and b['candidates'] == []
    assert align_speakers(rows, [])['speaker_count'] == 0
    assert align_speakers([], [])['rows'] == []


def test_boundary_contact_has_no_duration():
    a, b = align_speakers([row(0, 2, 'First'), row(2, 4, 'Second')],
                          [turn(0, 2, 'A'), turn(2, 4, 'B')])['rows']
    assert [a['speaker'], b['speaker']] == ['SPEAKER_01', 'SPEAKER_02']
    assert a['overlap'] == b['overlap'] == 0


def test_nested_rows_do_not_lose_active_intervals_or_include_future_turns():
    rows = [row(0, 10, 'long'), row(2, 3, 'short'), row(8, 9, 'later')]
    result = align_speakers(rows, [turn(0, 4, 'A'), turn(8, 10, 'B')])
    assert [r['status'] for r in result['rows']] == ['mixed', 'assigned', 'assigned']
    assert [r['speaker'] for r in result['rows']] == [None, 'SPEAKER_01', 'SPEAKER_02']


@pytest.mark.parametrize('start,end', [(-1,2), (0,0), (2,1), (math.nan,2),
                                        (0,math.inf), (True,2), ('0',2)])
def test_bad_time_rejected(start,end):
    with pytest.raises(ValueError):
        align_speakers([row(start,end,'x')], [])
    with pytest.raises(ValueError):
        align_speakers([], [turn(start,end,'A')])


@pytest.mark.parametrize('label', ['', '  ', None, 1])
def test_bad_speaker_label_rejected(label):
    with pytest.raises(ValueError):
        align_speakers([], [turn(0,1,label)])


@pytest.mark.parametrize('threshold', [0, -1, 1.01, math.nan, True, '0.8'])
def test_bad_threshold_rejected(threshold):
    with pytest.raises(ValueError):
        align_speakers([], [], min_coverage=threshold)


def test_minimum_coverage_is_configurable_not_a_probability():
    rows = [row(0,10,'x')]
    turns = [turn(0,7,'A')]
    assert align_speakers(rows, turns)['rows'][0]['status'] == 'partial'
    assert align_speakers(rows, turns, min_coverage=.7)['rows'][0]['status'] == 'assigned'


def test_four_hour_global_timeline_no_clip_label_reset():
    rows = [row(i*2, i*2+1, f'Row {i}', i//300+1) for i in range(7200)]
    turns = [turn(i*2, i*2+1, 'A' if i%2 == 0 else 'B') for i in range(7200)]
    result = align_speakers(rows, turns)
    assert result['speaker_count'] == 2
    assert all(r['status'] == 'assigned' and r['coverage'] == 1
               and r['speaker'] == ('SPEAKER_01' if i%2 == 0 else 'SPEAKER_02')
               for i,r in enumerate(result['rows']))
    assert [r['row'] for r in result['rows']] == rows
