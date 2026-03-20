class InsufficientInputException(Exception):
    def __init__(self, message: str, confidence: float):
        self.message = message
        self.confidence = confidence
        super().__init__(message)
