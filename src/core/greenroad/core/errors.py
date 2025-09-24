class RoadMapError(Exception):
    def __init__(self, *args: object) -> None:
        super().__init__(*args)


class ProfileValidationError(ValueError):
    def __init__(self, *args: object) -> None:
        super().__init__(*args)


class ProfileLoadError(Exception):
    def __init__(self, *args: object) -> None:
        super().__init__(*args)


class ProfileNotFoundError(ValueError):
    def __init__(self, profile_id: str) -> None:
        self.profile_id = profile_id
        super().__init__(f"No such profile: {profile_id}")
