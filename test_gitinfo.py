import gitinfo


def test_summary_is_available_in_a_repo():
    assert gitinfo.summary()['available'] is True


def test_summary_reports_commits_and_branch():
    s = gitinfo.summary()
    assert s['total_commits'] > 0
    assert isinstance(s['branch'], str) and s['branch']


def test_activity_covers_30_days():
    assert len(gitinfo.summary()['activity']) == 30


def test_contributors_are_ranked():
    counts = [c['count'] for c in gitinfo.summary()['contributors']]
    assert counts == sorted(counts, reverse=True)


def test_convention_score_is_a_percentage():
    assert 0 <= gitinfo.summary()['convention_pct'] <= 100


def test_failed_git_command_returns_empty():
    assert gitinfo._run(['not-a-real-git-command']) == ""
