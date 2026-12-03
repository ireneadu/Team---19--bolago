import enum


class Role(str, enum.Enum):
    HOUSEHOLD = "household"
    COLLECTOR = "collector"
    DISPATCHER = "dispatcher"
    RECYCLER = "recycler"
    MODERATOR = "moderator"
    ASSEMBLY_OFFICER = "assembly_officer"
    ADMIN = "admin"


# TODO: whoever builds a story adds its status enums here (see docs/data-model.md).
