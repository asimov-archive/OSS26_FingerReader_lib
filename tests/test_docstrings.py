"""공개 API(__all__ 의 함수·클래스와 public 메서드·property)에 docstring 이 있는지 검사.

__all__ 밖의 이름, cached_property·lru_cache 메서드, 상속받은 메서드는 검사하지 않음.
"""

import dataclasses
import inspect

import finger_reader_lib as m


def own_doc(obj, name):
    doc = (vars(obj).get("__doc__") or "").strip()
    # dataclass·NamedTuple이 자동으로 만드는 "Name(x: int)" 형태는 docstring으로 치지 않음
    generated = dataclasses.is_dataclass(obj) or hasattr(obj, "_fields")
    return bool(doc) and not (generated and doc.startswith(f"{name}("))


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
                if isinstance(val, (staticmethod, classmethod)):
                    val = val.__func__
                elif not (isinstance(val, property) or inspect.isfunction(val)):
                    continue
                if not (val.__doc__ or "").strip():
                    missing.append(f"{name}.{attr}")
        elif not (obj.__doc__ or "").strip():
            missing.append(name)
    assert not missing, f"missing docstrings: {missing}"
