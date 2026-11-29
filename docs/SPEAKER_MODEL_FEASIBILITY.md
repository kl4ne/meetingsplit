# Speaker diarization — bounded model feasibility review

2026-11-28 US Eastern. Based on main 0c6c675 and alignment checkpoint e8966c7 (31 focused tests passed). Research only; no model download, installation, credentials, inference, application build or production change. Current application requires CPython 3.14.10 x64, uses CTranslate2 CUDA 12/cuDNN 9 and has no PyTorch dependency.

## Upstream evidence and decision

1. **Sherpa-ONNX 2.0.3 — preferred runtime for first isolated feasibility test.** PyPI release 2026-11-22 supplies sherpa_onnx-2.0.3-cp314-cp314-win_amd64.whl, 2.5 MB, SHA256 8fd88f9758ff544095a0eed8a991acbf8ae97b696afcd4de453d1db810c4c733, Apache license. This is the wheel alone, NOT total installed footprint or RAM. Official offline API combines segmentation, speaker embeddings and clustering. CPU example documented; GPU on exact Windows build not confirmed. No PyTorch needed for documented ONNX inference path; full dependency resolution and DLL coexistence still need testing. Prefer separate optional worker/runtime, no base requirements changes.
   - Candidate segmentation: sherpa-onnx-pyannote-segmentation-3-0/model.onnx (full precision first), upstream pyannote/segmentation-3.0 MIT. Official sherpa conversion and archive links: https://k2-fsa.github.io/sherpa/onnx/speaker-diarization/models.html .
   - Candidate embedding: 3dspeaker_speech_eres2net_base_sv_zh-cn_3dspeaker_16k.onnx, official sherpa example. Original ModelScope iic/speech_eres2net_base_sv_zh-cn_3dspeaker_16k revision v1.0.1 per upstream code. Exact weights license not established: ModelScope page returned no readable content. Apache license on toolkit is not sufficient for weights. Alternative documented embedding nemo_en_titanet_small.onnx also requires exact upstream weight/license/provenance verification. Neither pair approved for execution or redistribution until exact receipts verified. Do not choose quantization or cluster threshold on intuition. Full precision is an initial test proposal, not proven superior on our recordings.
2. **pyannote Community-1 — fallback/reference candidate.** Official model card CC BY 4.0, initial access requires user agreement and Hugging Face account/token; local inference supported after provisioning, CPU default and CUDA optional. Outputs overlap-aware and exclusive diarization. pyannote.audio 4.1.1 package declares Python >=3.11, but that alone does not establish Windows 3.14 compatibility of PyTorch, torchcodec and transitive native deps. Heavier integration and user-account friction; defer, not rejected for accuracy. Preserve normal overlap-aware output, not exclusive labels as truth.
3. **NVIDIA NeMo streaming Sortformer 4spk-v2 — deferred.** Model card CC BY 4.0; model family targets four speakers, not unrestricted meeting speaker count. Exact Windows/Python runtime and GPU footprint not established; no reason to adopt before smaller runtime evaluated.
4. **RevAI Reverb diarization v1 — exclude for current product scope.** Sherpa documentation specifies non-commercial weights license; MeetingSplit permits business use. Do not confuse permissive runtime license with weights.

## References checked

- https://pypi.org/project/sherpa-onnx/2.0.3/ (wheel, version, tags and digest)
- https://k2-fsa.github.io/sherpa/onnx/speaker-diarization/index.html
- https://k2-fsa.github.io/sherpa/onnx/speaker-diarization/models.html (exact example combinations; Reverb restriction)
- https://k2-fsa.github.io/sherpa/onnx/c-api/html/speaker_diarization.html
- https://huggingface.co/pyannote/segmentation-3.0/blob/main/LICENSE
- https://github.com/modelscope/3D-Speaker/blob/main/speakerlab/bin/infer_sv_batch.py (model ID/revision)
- https://modelscope.cn/models/iic/speech_eres2net_base_sv_zh-cn_3dspeaker_16k (no readable license retrieved)
- https://huggingface.co/pyannote/speaker-diarization-community-1 (license, access, offline and benchmark)
- https://pypi.org/project/pyannote-audio/
- https://github.com/pyannote/pyannote-audio (PyTorch/torchcodec)
- https://huggingface.co/nvidia/diar_streaming_sortformer_4spk-v2

## Fixed next test protocol (proposed engineering gate, not measured)

Before execution obtain exact model asset revisions, SHA256, sizes, upstream weights notices and conversion provenance; verify optional runtime dependencies and their licenses; do not bypass gated access. Run isolated Windows x64 CPU preflight with no installation on owner machine. Use only independently annotated synthetic or consented publicly licensed speech fixture, not owner recordings. Two short fixtures: 3–4 speakers, recurring speakers, bilingual turns, silence, short interjections and overlap; include one scenario with >4 speakers before claiming general meeting support. Freeze reference timestamps before model run. Primary metric DER (missed speech + false alarm + speaker confusion / reference speaker time, overlap included, 0 collar, optimal recording-level mapping); record actual speaker count, confusion, overlap behavior, assignment coverage, unknown/mixed rows, elapsed seconds, RTF, peak process working set, and GPU memory only if GPU tested. Proposed go/no-go: DER <= 20% on each short fixture, no false forced labels for ambiguous intervals in alignment, unchanged transcript bytes, no network during inference, CPU RTF <= 1 on reported test hardware, peak RAM <= 2 GiB for short fixture. These are initial engineering targets, not guarantees, and not evidence for 4-hour recordings. Test bounded to one candidate configuration and one justified fallback if needed; no automatic threshold tuning on evaluation fixtures. If exact weights/license or runtime fails, stop and document. Long-duration and GPU trials only after short acceptance. No claims of model superiority from unrelated upstream benchmarks.

Next: resolve exact embedding weights license and asset digests, prepare reproducible fixture/metrics and isolated preflight. No dependency additions or model calls this turn. Native release gate remains false. Main and installed 1.0.1 unchanged.
