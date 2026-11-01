#!/bin/sh
exec git -c core.preloadIndex=false -c index.threads=1 -c pack.threads=1 -c fetch.parallel=1 -c submodule.fetchJobs=1 -c gc.auto=0 -c maintenance.auto=false -c core.hooksPath=/dev/null "$@"
