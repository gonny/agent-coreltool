import argparse
import json
import sys
from decimal import Decimal, InvalidOperation

from agent_coreltool.application.create_page import (
    CreatePageCommand,
    CreatePageUseCase,
)
from agent_coreltool.domain.page import LineStyle, SewingShape
from agent_coreltool.ports.document_creation import CreationState


class CLIInputError(ValueError):
    pass


class SingleValue(argparse.Action):
    def __call__(self, parser, namespace, values, option_string=None):
        if getattr(namespace, self.dest) is not None:
            raise CLIInputError(f"repeated option: {option_string}")
        setattr(namespace, self.dest, values)


def _unique_fields(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise CLIInputError(f"duplicate JSON field: {key}")
        result[key] = value
    return result


class JSONArgumentParser(argparse.ArgumentParser):
    def error(self, message):
        raise CLIInputError(message)


def _json_constant(value):
    raise CLIInputError(f"invalid JSON numeric value: {value}")


def _load_json_object(text):
    try:
        value = json.loads(
            text,
            object_pairs_hook=_unique_fields,
            parse_float=Decimal,
            parse_int=Decimal,
            parse_constant=_json_constant,
        )
    except json.JSONDecodeError as error:
        raise CLIInputError(f"invalid JSON: {error.msg}") from error
    if not isinstance(value, dict):
        raise CLIInputError("JSON input must be an object")
    return value


def _build_parser():
    parser = JSONArgumentParser(
        prog="python -m agent_coreltool",
        add_help=True,
    )
    subparsers = parser.add_subparsers(dest="subcommand", required=True)
    create_page = subparsers.add_parser(
        "create-page",
        help="create a new unsaved CorelDRAW page",
    )
    create_page.register("action", None, SingleValue)
    create_page.add_argument("--width")
    create_page.add_argument("--height")
    create_page.add_argument("--width-unit", choices=("mm", "cm"))
    create_page.add_argument("--height-unit", choices=("mm", "cm"))
    create_page.add_argument("--line-offset")
    create_page.add_argument("--line-style", choices=("dashed", "solid"))
    create_page.add_argument("--line-thickness")
    create_page.add_argument("--line-radius")
    create_page.add_argument("--cut-line", action="store_true")
    create_page.add_argument("--cut-line-radius")
    create_page.add_argument(
        "--sewing-shape",
        choices=("rectangle", "sides"),
        default=None,
    )
    create_page.add_argument("--holes", action="store_true")
    create_page.add_argument("--hole-diameter")
    create_page.add_argument("--hole-offset")
    create_page.add_argument("--center-line", action="store_true")
    create_page.add_argument("--json", nargs="?", const="-")
    create_page.add_argument("--fake", action="store_true")
    return parser


def _json_field(data, name, default=None, allowed=None):
    if name not in data:
        return default
    value = data[name]
    if allowed is not None and value not in allowed:
        raise CLIInputError(
            f"{name} must be one of: {', '.join(allowed)}"
        )
    return value


def _decimal_value(value, name):
    if isinstance(value, bool):
        raise CLIInputError(f"{name} must be a number")
    if isinstance(value, Decimal):
        if not value.is_finite():
            raise CLIInputError(f"{name} must be a finite number")
        return value
    if isinstance(value, int):
        return Decimal(value)
    if isinstance(value, str):
        text = value.strip()
        if not text:
            raise CLIInputError(f"{name} must be a number")
        try:
            number = Decimal(text)
        except InvalidOperation:
            raise CLIInputError(f"{name} must be a number")
        if not number.is_finite():
            raise CLIInputError(f"{name} must be a finite number")
        return number
    raise CLIInputError(f"{name} must be a number")


def _line_thickness(value):
    if value is None:
        return None
    if value == "hairline":
        return None
    return _decimal_value(value, "line_thickness")


def _command_from_arguments(namespace):
    cut_line_radius = _decimal_value(
        namespace.cut_line_radius
        if namespace.cut_line_radius is not None
        else "0",
        "cut_line_radius",
    )
    if cut_line_radius < 0:
        raise CLIInputError(
            "cut_line_radius must be greater than or equal to zero"
        )
    sewing_shape = (
        SewingShape(namespace.sewing_shape)
        if namespace.sewing_shape is not None
        else SewingShape.RECTANGLE
    )
    return CreatePageCommand(
        namespace.width,
        namespace.height,
        width_unit=namespace.width_unit or "mm",
        height_unit=namespace.height_unit or "mm",
        line_offset=(
            _decimal_value(namespace.line_offset, "line_offset")
            if namespace.line_offset is not None else None
        ),
        line_style=(
            LineStyle(namespace.line_style)
            if namespace.line_style is not None
            else LineStyle.DASHED
        ),
        line_thickness=_line_thickness(namespace.line_thickness),
        line_radius=_decimal_value(
            namespace.line_radius if namespace.line_radius is not None else "0",
            "line_radius",
        ),
        cut_line=namespace.cut_line,
        cut_line_radius=cut_line_radius,
        holes=namespace.holes,
        hole_diameter=_decimal_value(
            namespace.hole_diameter
            if namespace.hole_diameter is not None
            else "2.5",
            "hole_diameter",
        ),
        hole_offset=_decimal_value(
            namespace.hole_offset
            if namespace.hole_offset is not None
            else "3.25",
            "hole_offset",
        ),
        center_line=namespace.center_line,
        sewing_shape=sewing_shape,
    )


def _command_from_json(data):
    allowed_fields = {
        "width",
        "height",
        "width_unit",
        "height_unit",
        "line_offset",
        "line_style",
        "line_thickness",
        "line_radius",
        "cut_line",
        "cut_line_radius",
        "sewing_shape",
        "holes",
        "hole_diameter",
        "hole_offset",
        "center_line",
    }
    unknown = sorted(set(data) - allowed_fields)
    if unknown:
        raise CLIInputError(
            "unknown JSON field(s): " + ", ".join(unknown)
        )
    if "width" not in data or "height" not in data:
        raise CLIInputError("JSON input must contain width and height")

    width_unit = _json_field(
        data, "width_unit", "mm", allowed=("mm", "cm")
    )
    height_unit = _json_field(
        data, "height_unit", "mm", allowed=("mm", "cm")
    )
    line_style = _json_field(
        data, "line_style", "dashed", allowed=("dashed", "solid")
    )
    line_thickness = data.get("line_thickness", "hairline")
    if "line_thickness" in data and line_thickness is None:
        raise CLIInputError("line_thickness must be hairline or a number")
    if line_thickness is not None and line_thickness != "hairline":
        line_thickness = _decimal_value(
            line_thickness, "line_thickness"
        )
    else:
        line_thickness = None
    cut_line = data.get("cut_line", False)
    if not isinstance(cut_line, bool):
        raise CLIInputError("cut_line must be true or false")
    cut_line_radius = _decimal_value(
        data.get("cut_line_radius", "0"), "cut_line_radius"
    )
    if cut_line_radius < 0:
        raise CLIInputError(
            "cut_line_radius must be greater than or equal to zero"
        )
    sewing_shape = _json_field(
        data, "sewing_shape", "rectangle",
        allowed=("rectangle", "sides"),
    )
    holes = data.get("holes", False)
    if not isinstance(holes, bool):
        raise CLIInputError("holes must be true or false")
    center_line = data.get("center_line", False)
    if not isinstance(center_line, bool):
        raise CLIInputError("center_line must be true or false")
    hole_diameter = _decimal_value(
        data.get("hole_diameter", "2.5"), "hole_diameter"
    )
    hole_offset = _decimal_value(
        data.get("hole_offset", "3.25"), "hole_offset"
    )

    return CreatePageCommand(
        _decimal_value(data["width"], "width"),
        _decimal_value(data["height"], "height"),
        width_unit=width_unit,
        height_unit=height_unit,
        line_offset=(
            _decimal_value(data["line_offset"], "line_offset")
            if "line_offset" in data else None
        ),
        line_style=LineStyle(line_style),
        line_thickness=line_thickness,
        line_radius=_decimal_value(
            data.get("line_radius", "0"), "line_radius"
        ),
        cut_line=cut_line,
        cut_line_radius=cut_line_radius,
        holes=holes,
        hole_diameter=hole_diameter,
        hole_offset=hole_offset,
        center_line=center_line,
        sewing_shape=SewingShape(sewing_shape),
    )


def _emit(outcome, stdout, adapter=None, error=False, stderr=None):
    state_value = (
        outcome.state.value
        if hasattr(outcome.state, "value")
        else str(outcome.state)
    )
    payload = {
        "state": state_value,
        "message": outcome.message,
        "document_id": outcome.document_id,
    }
    if adapter is not None:
        payload["adapter"] = adapter
    stdout.write(json.dumps(payload, ensure_ascii=False) + "\n")
    if error and stderr is not None:
        stderr.write(outcome.message + "\n")

    if state_value == "success":
        return 0
    if state_value in ("partial", "unknown"):
        return 3
    return 2


def _outcome_for_message(state, message):
    from agent_coreltool.ports.document_creation import CreationOutcome

    return CreationOutcome(state, message)


def main(argv=None, *, stdin=None, stdout=None, stderr=None,
         platform=None, fake_adapter_factory=None,
         com_adapter_factory=None, use_case_factory=None):
    argv = sys.argv[1:] if argv is None else argv
    stdin = sys.stdin if stdin is None else stdin
    stdout = sys.stdout if stdout is None else stdout
    stderr = sys.stderr if stderr is None else stderr
    platform = sys.platform if platform is None else platform

    try:
        namespace = _build_parser().parse_args(argv)
        if namespace.subcommand != "create-page":
            raise CLIInputError("a supported subcommand is required")

        argument_mode = (
            any(
                getattr(namespace, name) is not None
                for name in (
                    "width",
                    "height",
                    "width_unit",
                    "height_unit",
                    "line_offset",
                    "line_style",
                    "line_thickness",
                    "line_radius",
                    "cut_line_radius",
                    "hole_diameter",
                    "hole_offset",
                )
            )
            or bool(namespace.cut_line)
            or bool(namespace.holes)
            or bool(namespace.center_line)
            or namespace.sewing_shape is not None
        )
        # Never read a terminal to probe for a second source.
        if argument_mode and namespace.json is not None:
            raise CLIInputError("JSON input cannot be combined with create-page arguments")
        if argument_mode or namespace.json not in (None, "-"):
            if stdin is not None and not stdin.isatty() and stdin.read().strip():
                raise CLIInputError("JSON input cannot be combined with another source")

        if argument_mode:
            command = _command_from_arguments(namespace)
        else:
            text = namespace.json
            if text in (None, "-"):
                text = stdin.read() if stdin is not None else ""
            if not text.strip():
                raise CLIInputError("width and height are required")
            command = _command_from_json(_load_json_object(text))
    except (CLIInputError, ValueError) as error:
        outcome = _outcome_for_message(
            CreationState.NOT_CREATED,
            f"Request rejected before document creation: {error}",
        )
        invalid_adapter = (
            "fake"
            if "--fake" in argv
            else None
        )
        return _emit(
            outcome,
            stdout,
            adapter=invalid_adapter,
            error=True,
            stderr=stderr,
        )

    if namespace.fake:
        if fake_adapter_factory is None:
            from agent_coreltool.adapters.fake_document_creation import (
                FakeDocumentCreation,
            )

            adapter = FakeDocumentCreation()
        else:
            adapter = fake_adapter_factory()
        adapter_name = "fake"
    else:
        if not platform.startswith("win"):
            outcome = _outcome_for_message(
                CreationState.NOT_CREATED,
                "CorelDRAW COM adapter is available only on Windows; "
                "use --fake only for test or demonstration mode.",
            )
            return _emit(
                outcome,
                stdout,
                adapter="coreldraw-com",
                error=True,
                stderr=stderr,
            )
        if com_adapter_factory is None:
            from agent_coreltool.adapters.coreldraw_document_creation import (
                CorelDrawDocumentCreation,
            )

            adapter = CorelDrawDocumentCreation()
        else:
            adapter = com_adapter_factory()
        adapter_name = "coreldraw-com"

    use_case = (
        use_case_factory(adapter)
        if use_case_factory is not None
        else CreatePageUseCase(adapter)
    )
    outcome = use_case.execute(command)
    return _emit(
        outcome,
        stdout,
        adapter=adapter_name,
        error=outcome.state is not CreationState.SUCCESS,
        stderr=stderr,
    )
