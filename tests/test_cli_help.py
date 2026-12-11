import pytest

from jevoss import suites
from jevoss.cli import main


@pytest.mark.parametrize(
    "argv",
    [
        ["--help"],
        ["eval", "--help"],
        ["probe", "--help"],
        ["calibrate", "--help"],
        ["compare", "--help"],
        ["ask", "--help"],
    ],
)
def test_help_exits_zero(argv):
    with pytest.raises(SystemExit) as exc:
        main(argv)
    assert exc.value.code == 0


def test_probe_rejects_unknown_probe(capsys):
    with pytest.raises(SystemExit) as exc:
        main(["probe", "typed-decisions", "--probes", "permutaton"])
    assert exc.value.code == 2
    err = capsys.readouterr().err
    assert "permutaton" in err
    for valid in ("permutation", "injection", "distractors", "noul", "determinism"):
        assert valid in err


@pytest.mark.parametrize("command", ["eval", "probe", "calibrate"])
def test_suite_commands_reject_unknown_suite(command, capsys):
    with pytest.raises(SystemExit) as exc:
        main([command, "typd-decisions"])

    assert exc.value.code == 2
    err = capsys.readouterr().err
    assert "typd-decisions" in err
    assert "Traceback" not in err
    for valid in suites.registry():
        assert valid in err
