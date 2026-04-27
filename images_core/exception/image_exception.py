from enum import Enum
from typing import Any, Optional, Dict


# --------------------------------------------------
#  ERROR CODES
# --------------------------------------------------
class ImageErrorCode(Enum):
    ALPHA_COLORS ="ALPHA_COLORS"
    TOO_MANY_COLORS = "TOO_MANY_COLORS"
    INVALID_PALETTE = "INVALID_PALETTE"
    INVALID_IMAGE_FORMAT = "INVALID_IMAGE_FORMAT"
    IMAGE_DECODE_ERROR = "IMAGE_DECODE_ERROR"
    CORRUPTED_IMAGE = "CORRUPTED_IMAGE"
    IMAGE_ERROR = "IMAGE_ERROR"  #
    FORBIDDEN = "IMAGE_FORBIDDEN"
    NOT_IMPLEMENTED ="NOT_IMPLEMENTED"

# --------------------------------------------------
#  BASE EXCEPTION
# --------------------------------------------------
class ImageServiceException(Exception):
    """
    Base exception for all image service errors.
    (PCX, palette, decoding, conversion, etc.)
    """

    def __init__(
        self,
        message: str,
        code: ImageErrorCode = ImageErrorCode.IMAGE_ERROR,
        details: Optional[Dict[str, Any]] = None
    ):
        self.message: str = message
        self.code: str = code.value
        self.details: Optional[Dict[str, Any]] = details

        super().__init__(message)


# --------------------------------------------------
#  TOO MANY COLORS (PCX LIMIT)
# --------------------------------------------------
class TooManyColorsError(ImageServiceException):
    def __init__( self, color_count: int, image_info: Optional[Any] = None,limit: int = 256):
        self.color_count: int = color_count
        self.limit: int = limit
        self.image_info: Optional[Any] = image_info

        message: str = f"[error] [Too Many Colors ] {image_info} ( current :{color_count} >limit: {limit} )"

        super().__init__(
            message=message,
            code=ImageErrorCode.TOO_MANY_COLORS,
            details={ "color_count": color_count, "limit": limit, "image_info": image_info }
        )
# --------------------------------------------------
#  ALPHA COLOR COLORS
# --------------------------------------------------

class AlphaColorsError(ImageServiceException):
    def __init__(self,message: str = "RGBA image contains transparent pixels",image_info: Optional[Any] = None,):
        self.image_info: Optional[Any] = image_info

        super().__init__(
            message=message,
            code=ImageErrorCode.ALPHA_COLORS,
            details={
                "image_info": image_info,
                "reason": "alpha channel contains non-opaque pixels (< 255)",
            },
        )

# --------------------------------------------------
#  INVALID PALETTE
# --------------------------------------------------
class InvalidPaletteError(ImageServiceException):
    def __init__( self, message: str = "Invalid palette", details: Optional[Dict[str, Any]] = None):
        super().__init__(
            message=message,
            code=ImageErrorCode.INVALID_PALETTE,
            details=details
        )


# --------------------------------------------------
# 🖼 IMAGE DECODE ERROR
# --------------------------------------------------
class ImageDecodeError(ImageServiceException):
    def __init__( self, message: str = "Failed to decode image", details: Optional[Dict[str, Any]] = None):
        super().__init__(
            message=message,
            code=ImageErrorCode.IMAGE_DECODE_ERROR,
            details=details
        )


# --------------------------------------------------
#  CORRUPTED IMAGE FILE
# --------------------------------------------------
class CorruptedImageError(ImageServiceException):
    def __init__( self, message: str = "Corrupted image file", details: Optional[Dict[str, Any]] = None ):
        super().__init__(
            message=message,
            code=ImageErrorCode.CORRUPTED_IMAGE,
            details=details
        )


# --------------------------------------------------
#  INVALID FORMAT (PCX / PNG / ETC)
# --------------------------------------------------
class InvalidImageFormatError(ImageServiceException):
    def __init__(  self,  format_name: Optional[str] = None,  message: str = "Invalid image format",  details: Optional[Dict[str, Any]] = None):
        full_message: str = f"{message}: {format_name}" if format_name else message

        super().__init__(
            message=full_message,
            code=ImageErrorCode.INVALID_IMAGE_FORMAT,
            details={ "format": format_name, "details": details }
        )
# --------------------------------------------------
#  ERROR PATH NOT FOUND
# --------------------------------------------------
class ErrorPathNotFound(ImageServiceException):
    def __init__(  self,  format_name: Optional[str] = None,  message: str = "File not found",  details: Optional[Dict[str, Any]] = None):
        full_message: str = f"{message}: {format_name}" if format_name else message

        super().__init__(
            message=full_message,
            code=ImageErrorCode.INVALID_IMAGE_FORMAT,
            details={ "format": format_name, "details": details }
        )

class ForbiddenPath(ImageServiceException):
    def __init__(self, message: str, details=None):
        super().__init__(
            message=message,
            code=ImageErrorCode.FORBIDDEN,  #
            details=details
        )
class ImageProcessNotImplementedError(ImageServiceException):
    def __init__(self, message: str="Image process Not implemented" , details=None):
        super().__init__(
            message=message,
            code=ImageErrorCode.NOT_IMPLEMENTED,  #
            details=details
        )