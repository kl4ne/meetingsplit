"""MeetingSplit native application / console-free portable readiness probe."""
import sys

if __name__ == '__main__':
    if '--ui-qa' in sys.argv:
        from desktop.ui_qa import main as ui_qa_main
        raise SystemExit(ui_qa_main(sys.argv[sys.argv.index('--ui-qa')+1]))
    if '--minutes-qa' in sys.argv:
        from desktop.hardware_qa import minutes_recovery
        pos=sys.argv.index('--minutes-qa')
        if len(sys.argv)!=pos+2:
            raise SystemExit('Usage: MeetingSplit.exe --minutes-qa <synthetic QA folder>')
        raise SystemExit(minutes_recovery(sys.argv[pos+1]))
    if '--protected-gpu-qa' in sys.argv:
        from desktop.protected_hardware_qa import main as protected_gpu_main
        pos=sys.argv.index('--protected-gpu-qa')
        if len(sys.argv)!=pos+2:
            raise SystemExit('Usage: MeetingSplit.exe --protected-gpu-qa <dedicated QA root>')
        raise SystemExit(protected_gpu_main(sys.argv[pos+1]))
    if '--hardware-qa' in sys.argv:
        from desktop.hardware_qa import main as hardware_main
        pos=sys.argv.index('--hardware-qa')
        raise SystemExit(hardware_main(*sys.argv[pos+1:pos+3]))
    if '--encrypted-inference-worker' in sys.argv:
        from engine.encrypted_inference import child as encrypted_inference_child
        pos=sys.argv.index('--encrypted-inference-worker')
        raise SystemExit(encrypted_inference_child(*sys.argv[pos+1:pos+2]))
    if '--inference-worker' in sys.argv:
        from engine.inference_worker import child as inference_child
        pos=sys.argv.index('--inference-worker')
        raise SystemExit(inference_child(*sys.argv[pos+1:pos+3]))
    if '--cuda-probe' in sys.argv:
        from desktop.cuda_probe import child
        pos=sys.argv.index('--cuda-probe')
        raise SystemExit(child(*sys.argv[pos+1:pos+4]))
    if '--configure-components' in sys.argv:
        from desktop.component_setup import main as component_main
        raise SystemExit(component_main())
    if '--self-check' in sys.argv:
        from desktop.self_check import main as check_main
        pos=sys.argv.index('--self-check')
        output_path=sys.argv[pos+1] if len(sys.argv)>pos+1 and not sys.argv[pos+1].startswith('--') else None
        raise SystemExit(check_main(output_path))
    from desktop.main import main
    main()
