# __main__.py
import logging
import argparse
from tides_pipe.manager import PipelineManager

def main():
    logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s")
    parser = argparse.ArgumentParser(description="Run the pipeline manager.")
    parser.add_argument("--config", type=str, help="Path to the configuration file")
    parser.add_argument("--modules", nargs="*", help="List of modules to run")
    parser.add_argument("--night", help="Night of observations to process")
    parser.add_argument("--objects", nargs="*", type=int, help="List of tides_ids to process (default is to find them automatically)")
    parser.add_argument("--env", default="operations", choices=["operations", "dev"], help="Delivery environment")
    parser.add_argument("--classify-only", action="store_true",
                        help="Re-run classification for already-ingested spectra of --night (no ingestion)")
    args = parser.parse_args()

    # No --config: fall back to $TIDES_CONFIG (set in the container), then config/config.yml
    manager = PipelineManager(modules=args.modules, config_path=args.config)
    if args.classify_only:
        if not args.night:
            parser.error("--classify-only needs --night")
        manager.classify_night(args.night, objects=args.objects, env=args.env)
    else:
        manager.run(night=args.night, objects=args.objects, env=args.env)

if __name__ == "__main__":
    main()
