import io
import json
from decimal import Decimal

import pytest

from agent_coreltool.adapters.fake_document_creation import FakeDocumentCreation
from agent_coreltool.cli import main
from agent_coreltool.domain.page import LineStyle


def run_cli(args, *, stdin="", platform="linux", fake_adapter=None,
            com_adapter=None):
    stdout = io.StringIO()
    stderr = io.StringIO()
    code = main(
        args,
        stdin=io.StringIO(stdin),
        stdout=stdout,
        stderr=stderr,
        platform=platform,
        fake_adapter_factory=(
            (lambda: fake_adapter) if fake_adapter is not None else None
        ),
        com_adapter_factory=(
            (lambda: com_adapter) if com_adapter is not None else None
        ),
    )
    return code, json.loads(stdout.getvalue()), stderr.getvalue()


def test_arguments_default_values_and_fake_output():
    code, payload, stderr = run_cli(
        ["create-page", "--width", "30", "--height", "40", "--fake"],
    )

    assert code == 0
    assert payload["state"] == "success"
    assert payload["document_id"] == "fake-document-1"
    assert payload["adapter"] == "fake"
    assert stderr == ""


def test_argument_line_overrides_are_passed_to_request():
    fake = FakeDocumentCreation()
    code, payload, _ = run_cli(
        [
            "create-page",
            "--width", "40",
            "--height", "30",
            "--width-unit", "mm",
            "--height-unit", "mm",
            "--line-offset", "2",
            "--line-style", "solid",
            "--line-thickness", "0.25",
            "--line-radius", "1",
            "--fake",
        ],
        fake_adapter=fake,
    )

    assert code == 0
    request = fake.calls[0]
    assert request.page.width_mm == Decimal("40")
    assert request.page.height_mm == Decimal("30")
    assert request.stitch_line.offset_mm == Decimal("2")
    assert request.stitch_line.style is LineStyle.SOLID
    assert request.stitch_line.thickness.value_mm == Decimal("0.25")
    assert request.stitch_line.radius_mm == Decimal("1")
    assert payload["adapter"] == "fake"


def test_json_argument_and_stdin_both_work():
    for args, stdin in (
        (
            ["create-page", "--fake", "--json",
             '{"width":30,"height":40,"width_unit":"mm","height_unit":"mm"}'],
            "",
        ),
        (
            ["create-page", "--fake"],
            '{"width":50,"height":20}',
        ),
        (
            ["create-page", "--fake", "--json"],
            '{"width":30,"height":40}',
        ),
    ):
        code, payload, stderr = run_cli(
            args,
            stdin=stdin,
        )
        assert code == 0
        assert payload["state"] == "success"
        assert stderr == ""


def test_json_line_overrides_preserve_other_defaults():
    fake = FakeDocumentCreation()
    code, payload, _ = run_cli(
        ["create-page", "--fake"],
        stdin=json.dumps({
            "width": 30,
            "height": 40,
            "line_offset": 2,
            "line_style": "solid",
        }),
        fake_adapter=fake,
    )

    assert code == 0
    line = fake.calls[0].stitch_line
    assert line.offset_mm == Decimal("2")
    assert line.style is LineStyle.SOLID
    assert line.thickness.is_hairline
    assert line.radius_mm == Decimal("0")
    assert payload["state"] == "success"


@pytest.mark.parametrize(
    "override, attribute, expected",
    [
        ("line_offset", "offset_mm", Decimal("2")),
        ("line_style", "style", LineStyle.SOLID),
        ("line_thickness", "thickness", Decimal("0.25")),
        ("line_radius", "radius_mm", Decimal("1")),
    ],
)
def test_json_individual_line_override(override, attribute, expected):
    fake = FakeDocumentCreation()
    value = (
        "solid" if override == "line_style"
        else 0.25 if override == "line_thickness"
        else 1 if override == "line_radius"
        else 2
    )
    code, payload, _ = run_cli(
        ["create-page", "--fake"],
        stdin=json.dumps({"width": 30, "height": 40, override: value}),
        fake_adapter=fake,
    )

    assert code == 0
    line = fake.calls[0].stitch_line
    actual = getattr(line, attribute)
    if attribute == "thickness":
        assert actual.value_mm == expected
    else:
        assert actual == expected
    assert payload["adapter"] == "fake"


def test_json_centimetre_units_are_converted_exactly():
    fake = FakeDocumentCreation()
    code, _, _ = run_cli(
        ["create-page", "--fake"],
        stdin=json.dumps({
            "width": 3,
            "height": 4,
            "width_unit": "cm",
            "height_unit": "cm",
        }),
        fake_adapter=fake,
    )

    assert code == 0
    request = fake.calls[0]
    assert request.page.width_mm == Decimal("30")
    assert request.page.height_mm == Decimal("40")


def test_cut_line_argument_and_json_parameters():
    fake = FakeDocumentCreation()
    code, payload, _ = run_cli(
        [
            "create-page", "--width", "30", "--height", "40",
            "--cut-line", "--cut-line-radius", "2", "--fake",
        ],
        fake_adapter=fake,
    )
    assert code == 0
    assert fake.calls[0].cut_line is not None
    assert fake.calls[0].cut_line.radius_mm == Decimal("2")
    assert payload["state"] == "success"

    fake = FakeDocumentCreation()
    code, _, _ = run_cli(
        ["create-page", "--fake"],
        stdin='{"width":30,"height":40,"cut_line":true,"cut_line_radius":1}',
        fake_adapter=fake,
    )
    assert code == 0
    assert fake.calls[0].cut_line is not None
    assert fake.calls[0].cut_line.radius_mm == Decimal("1")


def test_cut_line_disabled_and_invalid_radius_never_create_document():
    fake = FakeDocumentCreation()
    code, _, _ = run_cli(
        ["create-page", "--fake"],
        stdin='{"width":30,"height":40,"cut_line":false}',
        fake_adapter=fake,
    )
    assert code == 0
    assert fake.calls[0].cut_line is None

    code, payload, stderr = run_cli(
        [
            "create-page", "--width", "30", "--height", "40",
            "--cut-line", "--cut-line-radius", "-1", "--fake",
        ],
    )
    assert code == 2
    assert payload["document_id"] is None
    assert "cut_line_radius" in stderr


def test_slice_002_arguments_and_json_are_passed():
    fake = FakeDocumentCreation()
    code, payload, _ = run_cli(
        [
            "create-page",
            "--width", "30",
            "--height", "40",
            "--sewing-shape", "sides",
            "--hole-diameter", "2.5",
            "--hole-offset", "3.25",
            "--holes",
            "--center-line",
            "--fake",
        ],
        fake_adapter=fake,
    )
    assert code == 0
    request = fake.calls[0]
    assert request.stitch_line.shape.value == "sides"
    assert request.stitch_line.offset_mm == Decimal("1.5")
    assert request.holes.diameter_mm == Decimal("2.5")
    assert request.holes.offset_mm == Decimal("3.25")
    assert request.center_line is not None
    assert payload["adapter"] == "fake"

    fake = FakeDocumentCreation()
    code, _, _ = run_cli(
        ["create-page", "--fake"],
        stdin=json.dumps({
            "width": 20,
            "height": 50,
            "holes": True,
            "center_line": True,
            "sewing_shape": "sides",
        }),
        fake_adapter=fake,
    )
    assert code == 0
    request = fake.calls[0]
    assert request.holes is not None
    assert request.center_line is not None
    assert request.stitch_line.offset_mm == Decimal("1.5")


@pytest.mark.parametrize(
    "stdin",
    [
        '{"width":30,"height":2,"sewing_shape":"sides"}',
        '{"width":30,"height":40,"holes":"yes"}',
        '{"width":30,"height":40,"center_line":"yes"}',
        '{"width":30,"height":40,"sewing_shape":"unknown"}',
    ],
)
def test_slice_002_invalid_input_never_calls_port(stdin):
    fake = FakeDocumentCreation()
    code, payload, stderr = run_cli(
        ["create-page", "--fake"],
        stdin=stdin,
        fake_adapter=fake,
    )
    assert code == 2
    assert payload["state"] == "not_created"
    assert fake.calls == []
    assert stderr


@pytest.mark.parametrize(
    "args, stdin",
    [
        (["create-page", "--fake"], ""),
        (
            ["create-page", "--width", "30", "--height", "40",
             "--width-unit", "in", "--fake"],
            "",
        ),
        (
            ["create-page", "--width", "30", "--fake",
             "--json", '{"width":30,"height":40}'],
            "",
        ),
        (["create-page", "--fake"], '{"width":30,"unknown":40}'),
        (["create-page", "--fake"], '["not","an","object"]'),
        (["create-page", "--fake"], '{"width":30,"height":40,"width_unit":"in"}'),
        (["create-page", "--fake"], '{"width":true,"height":40}'),
        (["create-page", "--fake"], '{"width":30,"height":40,"cut_line":"yes"}'),
        (["create-page", "--fake"], '{"width":30,"height":40,"cut_line":true,"cut_line_radius":-1}'),
    ],
)
def test_rejected_input_never_calls_port(args, stdin):
    class MustNotRunUseCase:
        def __init__(self, adapter):
            raise AssertionError("use case/port must not be constructed")

    stdout = io.StringIO()
    stderr = io.StringIO()
    code = main(
        args,
        stdin=io.StringIO(stdin),
        stdout=stdout,
        stderr=stderr,
        platform="linux",
        use_case_factory=MustNotRunUseCase,
    )
    payload = json.loads(stdout.getvalue())

    assert code == 2
    assert payload["state"] == "not_created"
    assert payload["document_id"] is None
    if "--fake" in args:
        assert payload["adapter"] == "fake"
    assert stderr.getvalue()


def test_json_cannot_be_combined_with_new_cli_flags():
    code, payload, stderr = run_cli(
        [
            "create-page",
            "--width", "30",
            "--height", "40",
            "--holes",
            "--fake",
            "--json",
            '{"width":30,"height":40}',
        ],
    )
    assert code == 2
    assert payload["state"] == "not_created"
    assert "JSON input cannot be combined" in stderr

    code, payload, stderr = run_cli(
        ["create-page", "--holes", "--fake"],
        stdin='{"width":30,"height":40}',
    )
    assert code == 2
    assert payload["state"] == "not_created"
    assert "JSON input cannot be combined" in stderr


def test_domain_rejection_never_calls_fake_port():
    fake = FakeDocumentCreation()
    code, payload, stderr = run_cli(
        ["create-page", "--fake"],
        stdin='{"width":30,"height":0}',
        fake_adapter=fake,
    )

    assert code == 2
    assert payload["state"] == "not_created"
    assert fake.calls == []
    assert "height must be greater than zero" in stderr


@pytest.mark.parametrize(
    "mode, expected_state, expected_code",
    [
        ("success", "success", 0),
        ("not_created", "not_created", 2),
        ("partial", "partial", 3),
        ("unknown", "unknown", 3),
    ],
)
def test_fake_exit_codes_and_json_states(mode, expected_state, expected_code):
    fake = FakeDocumentCreation(mode=mode)
    code, payload, _ = run_cli(
        ["create-page", "--width", "30", "--height", "40", "--fake"],
        fake_adapter=fake,
    )

    assert code == expected_code
    assert payload["state"] == expected_state
    assert payload["document_id"] == (
        "fake-document-1" if mode in ("success", "partial") else None
    )
    assert payload["adapter"] == "fake"


def test_default_adapter_outside_windows_is_not_silently_fake():
    code, payload, stderr = run_cli(
        ["create-page", "--width", "30", "--height", "40"],
        platform="linux",
    )

    assert code == 2
    assert payload["state"] == "not_created"
    assert payload["adapter"] == "coreldraw-com"
    assert "only on Windows" in payload["message"]
    assert "only on Windows" in stderr


def test_default_adapter_on_windows_calls_com_adapter():
    fake_com = FakeDocumentCreation()
    code, payload, _ = run_cli(
        ["create-page", "--width", "30", "--height", "40"],
        platform="win32",
        com_adapter=fake_com,
    )

    assert code == 0
    assert payload["adapter"] == "coreldraw-com"
    assert len(fake_com.calls) == 1


@pytest.mark.parametrize("args,piped", [
    (["--width", "30", "--width=50", "--height", "40"], ""),
    (["--width", "30", "--height", "40", "--line-offset", "1", "--line-offset", "2"], ""),
    (["--width", "30", "--height", "40"], '{"width":50,"height":40}'),
    (["--json", '{"width":30,"height":40}'], '{"width":50,"height":40}'),
    (["--json", '{"width":30,"height":40}', "--json", '{"width":50,"height":40}'], ""),
    (["--json", '{"width":30,"width":50,"height":40}'], ""),
    (["--json"], '{"width":30,"width":50,"height":40}'),
    (["--json", "-"], '{"width":30,"height":40,"height":50}'),
    ([], '{"width":30,"height":40,"holes":true,"holes":false}'),
])
def test_ambiguous_input_never_calls_port(args, piped):
    fake = FakeDocumentCreation()
    code, payload, _ = run_cli(["create-page", "--fake", *args],
                               stdin=piped, fake_adapter=fake)
    assert (code, payload["state"], payload["document_id"]) == (2, "not_created", None)
    assert fake.calls == []


def test_argument_mode_does_not_read_terminal():
    class Terminal:
        def isatty(self):
            return True

        def read(self):
            pytest.fail("unexpected terminal read")

    assert main(["create-page", "--fake", "--width", "30", "--height", "40"],
                stdin=Terminal(), stdout=io.StringIO()) == 0


@pytest.mark.parametrize("args", [
    ["--width", "3.0000000000000000001", "--height", "40"],
    ["--json", '{"width":30,"height":3.0000000000000000001,"sewing_shape":"sides"}'],
    ["--width", "30", "--height", "30.00000000000000001", "--holes"],
    ["--width", "1e400", "--height", "40"],
    ["--width", "30", "--height", "8", "--holes", "--hole-offset", "14.99999999999999999999",
     "--hole-diameter", "1e-20"],
    ["--width", "30", "--height", "40", "--line-thickness", "1e-400"],
])
def test_unrepresentable_geometry_never_calls_port(args):
    fake = FakeDocumentCreation()
    code, payload, _ = run_cli(["create-page", "--fake", *args], fake_adapter=fake)
    assert (code, payload["state"], payload["document_id"]) == (2, "not_created", None)
    assert fake.calls == []


@pytest.mark.parametrize("shape", ["rectangle", "sides"])
@pytest.mark.parametrize("width,code", [("2.999", 2), ("3", 2), ("3.001", 0)])
def test_default_offset_boundary(shape, width, code):
    fake = FakeDocumentCreation()
    args = ["create-page", "--fake", "--width", width, "--height", "8",
            "--sewing-shape", shape]
    assert run_cli(args, fake_adapter=fake)[0] == code
    assert len(fake.calls) == (1 if code == 0 else 0)
