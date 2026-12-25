from dataclasses import dataclass
from scanner.cli import scan_text


@dataclass
class Sample:
    name: str
    content: str
    is_secret: bool


CORPUS: list[Sample] = [
    Sample('aws_key_prod', 'AWS_ACCESS_KEY_ID = "AKIAIOSFODNN7EXAMPLE"', True),
    Sample('github_pat', 'GITHUB_TOKEN="ghp_a1B2c3D4e5F6g7H8i9J0k1L2m3N4o5P6q7R8"', True),
    Sample('stripe_fixture', 'STRIPE_KEY = "rk_test_51H8xY2KzL9mN0pQrStUvWxYz1234"', True),
    Sample('jwt_token', 'AUTH="eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJzdWIiOiIxMjM0NTY3ODkwIn0"', True),
    Sample('high_entropy_api_secret', 'SECRET_VALUE = "9xK2mP7qR4tV8wZ1bN5cF3hJ6lD0gS"', True),
    Sample('dummy_placeholder', 'API_KEY = "example_9xK2mP7qR4tV8wZ1bN5cF3hJ6lD0gS"', False),
    Sample('fake_test_token', 'TEST_KEY = "fake_aB3dE5fG7hI9jK1lM3nO5pQ7rS9tU1"', False),
    Sample('uuid_literal', 'REQUEST_ID = "550e8400-e29b-41d4-a716-446655440000"', False),
    Sample('normal_config', 'DATABASE_HOST = "localhost"', False),
    Sample('comment_doc', '# Remember to rotate credentials every 90 days', False),
]


@dataclass
class EvalResult:
    tp: int
    fp: int
    fn: int
    tn: int
    precision: float
    recall: float
    f1: float


def evaluate(entropy_threshold: float) -> EvalResult:
    tp = fp = fn = tn = 0
    for sample in CORPUS:
        predicted = len(scan_text(sample.content, sample.name, entropy_threshold)) > 0
        if sample.is_secret and predicted:
            tp += 1
        elif not sample.is_secret and predicted:
            fp += 1
        elif sample.is_secret and not predicted:
            fn += 1
        else:
            tn += 1
    precision = tp / (tp + fp) if (tp + fp) else 0.0
    recall = tp / (tp + fn) if (tp + fn) else 0.0
    f1 = (2 * precision * recall / (precision + recall)) if (precision + recall) else 0.0
    return EvalResult(tp, fp, fn, tn, round(precision, 2), round(recall, 2), round(f1, 2))


if __name__ == '__main__':
    for threshold in (3.5, 4.0, 4.5, 5.0):
        print(f'entropy_threshold={threshold} -> {evaluate(threshold)}')