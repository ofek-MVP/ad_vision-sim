"""Request validation for Store Mockup Bot."""

from __future__ import annotations

from pathlib import Path

from models.enums import Orientation
from models.presets import allowed_mounts_for_screen
from models.schemas import MockupRequest, ValidationIssue, ValidationResult


class RequestValidationError(Exception):
    """Raised when a request fails pre-generation validation."""

    def __init__(self, result: ValidationResult):
        super().__init__("request validation failed")
        self.result = result


class RequestValidator:
    """Validate request-level business rules before generation."""

    def validate(self, request: MockupRequest) -> ValidationResult:
        issues: list[ValidationIssue] = []

        if request.orientation not in {Orientation.LANDSCAPE, Orientation.STRETCH}:
            issues.append(
                ValidationIssue(
                    code="INVALID_ORIENTATION",
                    field="orientation",
                    message="Portrait orientation is not supported.",
                )
            )

        allowed_mounts = allowed_mounts_for_screen(request.screen_size)
        if request.mount_type not in allowed_mounts:
            issues.append(
                ValidationIssue(
                    code="INVALID_SCREEN_MOUNT_COMBINATION",
                    field="mount_type",
                    message=(
                        f"{request.screen_size.value} supports only "
                        f"{', '.join(mount.value for mount in allowed_mounts)}."
                    ),
                )
            )

        if not Path(request.image_path).exists():
            issues.append(
                ValidationIssue(
                    code="INPUT_IMAGE_NOT_FOUND",
                    field="image_path",
                    message="Input image path does not exist.",
                )
            )

        is_valid = not issues
        return ValidationResult(is_valid=is_valid, issues=issues)

    def validate_or_raise(self, request: MockupRequest) -> ValidationResult:
        """Validate the request and raise on failure."""

        result = self.validate(request)
        if not result.is_valid:
            raise RequestValidationError(result)
        return result
