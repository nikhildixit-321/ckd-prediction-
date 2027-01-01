import sys


def format_error_message(error: Exception, error_detail: sys) -> str:
    _, _, exc_tb = error_detail.exc_info()
    if exc_tb is None:
        return str(error)
    file_name = exc_tb.tb_frame.f_code.co_filename
    line_no = exc_tb.tb_lineno
    return f"Error in [{file_name}] at line [{line_no}]: {error}"


class CKDException(Exception):
    def __init__(self, error_message: Exception, error_detail: sys):
        super().__init__(str(error_message))
        self.error_message = format_error_message(error_message, error_detail)

    def __str__(self) -> str:
        return self.error_message
