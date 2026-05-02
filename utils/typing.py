def runtime_placeholder(cls: type) -> type:
    class _Meta(type):
        def __instancecheck__(self, instance: object) -> bool:
            raise RuntimeError(f"{cls.__name__} is a TYPE_CHECKING-only import")
    return _Meta(cls.__name__, (), {})
    