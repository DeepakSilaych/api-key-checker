from dataclasses import dataclass, field


@dataclass
class HealthResult:
    provider: str
    connected: bool = False
    latency_ms: float = 0.0
    models: list[str] = field(default_factory=list)
    default_model: str = ""
    test_response: str = ""
    error: str = ""

    @property
    def passed(self) -> bool:
        return self.connected and self.test_response != "" and self.error == ""
