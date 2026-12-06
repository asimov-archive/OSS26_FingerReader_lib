"""공개 API(__all__ 의 함수·클래스와 public 메서드·property)에 docstring 이 있는지 검사."""

import inspect

import fruit_ninja as m


def own_doc(obj, name):
    doc = vars(obj).get("__doc__")
    # dataclass·NamedTuple이 자동으로 만드는 "Name(x: int)" 형태는 docstring으로 치지 않음
    return bool(doc) and not doc.startswith(f"{name}(")


def test_public_api_has_docstrings():
    missing = []
    assert m.__all__, "__all__ is empty"
    for name in m.__all__:
        obj = getattr(m, name)
        if inspect.isclass(obj):
            if not own_doc(obj, name):
                missing.append(name)
            for attr, val in vars(obj).items():
                if attr.startswith("_"):
                    continue
                if isinstance(val, property):
                    val = val.fget
                elif isinstance(val, (staticmethod, classmethod)):
                    val = val.__func__
                elif not inspect.isfunction(val):
                    continue
                if not val.__doc__:
                    missing.append(f"{name}.{attr}")
        elif not obj.__doc__:
            missing.append(name)
    assert not missing, f"missing docstrings: {missing}"
