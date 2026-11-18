"""Use the pinned fg1412 puzzle program with the 385-character prefix layout."""

PREFIXES = (37, 38, 44, 38, 51, 46, 44, 45, 42)
PRACTICE_CASES = ('en0', 'fi0')
PRACTICE_BUDGET = 600


def configure(practice=False):
    import lb1394_common
    import fg1412_common
    import fg1412_job

    lb1394_common.PREFIXES = PREFIXES
    fg1412_common.PREFIXES = PREFIXES
    if practice:
        fg1412_job.CASES = PRACTICE_CASES
        fg1412_job.BUDGET = PRACTICE_BUDGET
        fg1412_job.CUTOFFS = (PRACTICE_BUDGET,)
    return fg1412_job


def main():
    import sys

    practice = '--fg1438-practice' in sys.argv
    if practice:
        sys.argv.remove('--fg1438-practice')
    configure(practice).main()


if __name__ == '__main__':
    main()
