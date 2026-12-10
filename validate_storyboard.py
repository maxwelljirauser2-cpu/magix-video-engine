
import json
import sys
import re
from pathlib import Path
from functools import lru_cache


# ==========================================
# MAGIX STORYBOARD VALIDATOR V1.0
# ==========================================

BASE_DIR = Path(__file__).resolve().parent

STORYBOARD_FILE = BASE_DIR / "storyboard.json"
TEMPLATES_FILE = BASE_DIR / "video_templates.json"
CATALOG_FILE = BASE_DIR / "animation_catalog.json"
QUEUE_FILE = BASE_DIR / "publishing_queue.json"

errors = []
warnings = []


def error(message):
    errors.append(message)


def warn(message):
    warnings.append(message)


def load_json(path):

    if not path.exists():
        raise FileNotFoundError(
            f"Missing file: {path.name}"
        )

    with path.open(encoding="utf-8") as f:
        return json.load(f)


def is_text(value):

    return (
        isinstance(value, str)
        and bool(value.strip())
    )


def require_text(data, field, label):

    if not is_text(data.get(field)):
        error(f"{label}: invalid or empty {field}")


def python_display(value):

    return str(value)


# ==========================================
# TEMPLATE SEQUENCE VALIDATION
# ==========================================

def validate_sequence(scenes, template):

    sequence = template["sequence"]

    scene_types = tuple(
        scene.get("type")
        for scene in scenes
    )

    @lru_cache(maxsize=None)
    def match(role_index, scene_index):

        if role_index == len(sequence):
            return scene_index == len(scene_types)

        role = sequence[role_index]

        minimum = 1 if role.get(
            "required", False
        ) else 0

        maximum = role.get("max_repeats", 1)

        allowed = role["allowed_types"]

        for count in range(minimum, maximum + 1):

            end = scene_index + count

            if end > len(scene_types):
                continue

            selected = scene_types[
                scene_index:end
            ]

            if all(t in allowed for t in selected):

                if match(role_index + 1, end):
                    return True

        return False

    if not match(0, 0):

        error(
            "Scene sequence does not match "
            "the selected video template: "
            + " -> ".join(
                str(t) for t in scene_types
            )
        )


# ==========================================
# ROOT VALIDATION
# ==========================================

def validate_root(storyboard, queue, templates):

    required = [
        "schema_version",
        "queue_id",
        "template",
        "series",
        "episode",
        "topic",
        "brand",
        "website",
        "voice",
        "speed",
        "scenes",
        "facebook"
    ]

    for field in required:

        if field not in storyboard:
            error(f"Missing root field: {field}")

    for field in [
        "schema_version",
        "queue_id",
        "template",
        "series",
        "episode",
        "topic",
        "brand",
        "website",
        "voice"
    ]:

        require_text(storyboard, field, "Root")

    if storyboard.get("schema_version") != "1.2":

        error("Unsupported storyboard schema version")

    defaults = templates["defaults"]

    for field in ["brand", "website", "voice"]:

        if storyboard.get(field) != defaults[field]:

            error(f"Unexpected value for {field}")

    speed = storyboard.get("speed")

    if (
        type(speed) not in (int, float)
        or speed != defaults["speed"]
    ):

        error("Unexpected narration speed")

    queue_id = storyboard.get("queue_id")

    selected = next(
        (
            item for item in queue["queue"]
            if item["id"] == queue_id
        ),
        None
    )

    if selected is None:

        error(f"Unknown queue ID: {queue_id}")

    else:

        for field in [
            "topic", "series", "template"
        ]:

            if storyboard.get(field) != selected[field]:

                error(
                    f"Queue mismatch for {field}"
                )

        expected_episode = re.sub(
            r"^\D+", "", selected["id"]
        )

        if storyboard.get("episode") != expected_episode:

            error("Episode does not match queue ID")

        if selected.get("status") not in [
            "pending", "processing"
        ]:

            error(
                "Queue item is not available "
                "for generation"
            )

    template_id = storyboard.get("template")

    template = templates["templates"].get(
        template_id
    )

    if template is None:

        error(f"Unknown template: {template_id}")

    return template


# ==========================================
# CODE VALIDATION
# ==========================================

def validate_code(scene, label, defaults):

    if "code" not in scene:
        return

    code = scene["code"]

    if not isinstance(code, list) or not code:

        error(f"{label}: code must be a nonempty array")
        return

    if not all(isinstance(line, str) for line in code):

        error(f"{label}: code lines must be strings")
        return

    if len(code) > defaults["max_code_lines"]:

        error(f"{label}: too many code lines")

    if any("\n" in line or "\r" in line for line in code):

        error(
            f"{label}: each code array item "
            "must contain one line"
        )

    for line in code:

        if len(line) > 50:

            warn(
                f"{label}: long code line: {line}"
            )

    # Syntax checking only.
    # This does NOT execute generated code.

    source = "\n".join(code)

    try:

        compile(source, "<storyboard>", "exec")

    except SyntaxError as exc:

        error(
            f"{label}: invalid Python syntax: "
            f"{exc.msg}"
        )


# ==========================================
# SCENE VALIDATION
# ==========================================

def validate_scenes(
    storyboard,
    catalog,
    templates,
    template
):

    scenes = storyboard.get("scenes")

    if not isinstance(scenes, list) or not scenes:

        error("Scenes must be a nonempty array")
        return

    if not all(isinstance(s, dict) for s in scenes):

        error("Every scene must be an object")
        return

    defaults = templates["defaults"]

    components = catalog["components"]

    if scenes[0].get("type") != "hook":

        error("First scene must be hook")

    if scenes[-1].get("type") != "cta":

        error("Final scene must be cta")

    if template:

        if not (
            template["min_scenes"]
            <= len(scenes)
            <= template["max_scenes"]
        ):

            error("Scene count violates template limits")

        validate_sequence(scenes, template)

    seen_ids = set()

    total_words = 0

    collection = None
    dictionary = None
    dictionary_variable = None

    previous_type = None

    for position, scene in enumerate(scenes, 1):

        scene_id = scene.get("id")

        scene_type = scene.get("type")

        label = f"Scene {position} ({scene_id})"

        for field in catalog["common_required_fields"]:

            require_text(scene, field, label)

        if is_text(scene_id):

            if scene_id in seen_ids:

                error(f"{label}: duplicate ID")

            seen_ids.add(scene_id)

        if not isinstance(scene_type, str):

            error(f"{label}: invalid scene type")
            continue

        if scene_type not in components:

            error(
                f"{label}: unsupported type "
                f"{scene_type}"
            )

            continue

        component = components[scene_type]

        for field in component["required"]:

            if field not in scene:

                error(
                    f"{label}: missing field {field}"
                )

        narration = scene.get("narration", "")

        if isinstance(narration, str):

            words = len(narration.split())

            total_words += words

            if words > 30:

                warn(
                    f"{label}: narration has "
                    f"{words} words"
                )

        for field in [
            "title",
            "description",
            "subtitle",
            "question",
            "variable",
            "before_type",
            "after_type",
            "operation",
            "condition"
        ]:

            if field in scene:

                require_text(scene, field, label)

        validate_code(scene, label, defaults)

        # Reset state when unrelated scenes appear.

        if scene_type not in [
            "collection", "index_access"
        ]:

            collection = None

        if scene_type not in [
            "key_value", "key_access"
        ]:

            dictionary = None
            dictionary_variable = None

        # COLLECTION AND LOOP

        if scene_type in ["collection", "loop"]:

            items = scene.get("items")

            if (
                not isinstance(items, list)
                or not 1 <= len(items)
                <= defaults["max_collection_items"]
            ):

                error(f"{label}: invalid items array")

            elif scene_type == "collection":

                collection = items

        # INDEX ACCESS

        elif scene_type == "index_access":

            index = scene.get("index")

            if (
                previous_type not in [
                    "collection", "index_access"
                ]
                or collection is None
            ):

                error(
                    f"{label}: index_access "
                    "requires a collection"
                )

            elif (
                type(index) is not int
                or not 0 <= index < len(collection)
            ):

                error(f"{label}: invalid index")

            elif python_display(
                collection[index]
            ) != str(scene.get("output")):

                error(
                    f"{label}: incorrect index output"
                )

        # DICTIONARY

        elif scene_type == "key_value":

            items = scene.get("items")

            dictionary_variable = scene.get(
                "variable", "Dictionary"
            )

            if (
                not isinstance(items, list)
                or not 1 <= len(items)
                <= defaults["max_dictionary_items"]
            ):

                error(f"{label}: invalid dictionary items")

            else:

                dictionary = {}

                for item in items:

                    if (
                        not isinstance(item, dict)
                        or not is_text(item.get("key"))
                        or "value" not in item
                    ):

                        error(
                            f"{label}: invalid "
                            "dictionary item"
                        )

                        continue

                    key = item["key"]

                    if key in dictionary:

                        error(
                            f"{label}: duplicate key {key}"
                        )

                    dictionary[key] = item["value"]

        # KEY ACCESS

        elif scene_type == "key_access":

            key = scene.get("key")

            if (
                previous_type not in [
                    "key_value", "key_access"
                ]
                or dictionary is None
            ):

                error(
                    f"{label}: key_access "
                    "requires a dictionary"
                )

            elif not isinstance(key, str):

                error(f"{label}: key must be a string")

            elif key not in dictionary:

                error(f"{label}: unknown key {key}")

            else:

                if scene.get(
                    "variable",
                    dictionary_variable
                ) != dictionary_variable:

                    error(
                        f"{label}: dictionary "
                        "variable mismatch"
                    )

                if python_display(
                    dictionary[key]
                ) != str(scene.get("output")):

                    error(
                        f"{label}: incorrect key output"
                    )

        # CONDITION

        elif scene_type == "condition":

            if type(scene.get("result")) is not bool:

                error(
                    f"{label}: result must be boolean"
                )

        # COMPARISON

        elif scene_type == "comparison":

            for side in ["left", "right"]:

                card = scene.get(side)

                if not isinstance(card, dict):

                    error(
                        f"{label}: invalid {side} card"
                    )

                    continue

                require_text(card, "title", label)

                points = card.get("points")

                if (
                    not isinstance(points, list)
                    or not 1 <= len(points) <= 3
                    or not all(
                        is_text(p) for p in points
                    )
                ):

                    error(
                        f"{label}: invalid "
                        f"{side} comparison points"
                    )

        previous_type = scene_type

    print(f"Total scenes: {len(scenes)}")
    print(f"Narration words: {total_words}")

    if template:

        target = template["target_words"]

        if not target * 0.65 <= total_words <= target * 1.35:

            warn(
                f"Narration word count {total_words} "
                f"differs from target {target}"
            )

    estimated_seconds = total_words / 140 * 60

    print(
        f"Estimated narration: "
        f"{estimated_seconds:.1f} seconds"
    )


# ==========================================
# FACEBOOK VALIDATION
# ==========================================

def validate_facebook(storyboard):

    facebook = storyboard.get("facebook")

    if not isinstance(facebook, dict):

        error("Missing or invalid Facebook object")
        return

    require_text(facebook, "caption", "Facebook")

    hashtags = facebook.get("hashtags")

    if not isinstance(hashtags, list):

        error("Facebook hashtags must be an array")
        return

    if not 5 <= len(hashtags) <= 8:

        error("Facebook requires 5 to 8 hashtags")

    for tag in hashtags:

        if (
            not isinstance(tag, str)
            or not re.fullmatch(r"#[\w]+", tag)
        ):

            error(f"Invalid hashtag: {tag}")

    valid_tags = {
        tag.lower()
        for tag in hashtags
        if isinstance(tag, str)
    }

    for required in [
        "#python", "#powershellacademy"
    ]:

        if required not in valid_tags:

            error(f"Missing hashtag: {required}")

    if len(valid_tags) != len(hashtags):

        error("Duplicate Facebook hashtags")


# ==========================================
# MAIN
# ==========================================

def main():

    print("=" * 55)
    print("MAGIX STORYBOARD VALIDATOR V1.0")
    print("=" * 55)

    try:

        storyboard = load_json(STORYBOARD_FILE)
        templates = load_json(TEMPLATES_FILE)
        catalog = load_json(CATALOG_FILE)
        queue = load_json(QUEUE_FILE)

        if not isinstance(storyboard, dict):

            raise ValueError(
                "Storyboard root must be an object"
            )

        print(
            f"Topic: {storyboard.get('topic')}"
        )

        print(
            f"Queue ID: {storyboard.get('queue_id')}"
        )

        print(
            f"Template: {storyboard.get('template')}"
        )

        template = validate_root(
            storyboard,
            queue,
            templates
        )

        validate_scenes(
            storyboard,
            catalog,
            templates,
            template
        )

        validate_facebook(storyboard)

    except Exception as exc:

        error(f"Validation exception: {exc}")

    print()

    for message in warnings:

        print(f"WARNING: {message}")

    for message in errors:

        print(f"ERROR: {message}")

    print()
    print(f"Warnings: {len(warnings)}")
    print(f"Errors: {len(errors)}")

    if errors:

        print("STORYBOARD VALIDATION FAILED")
        return 1

    print("STORYBOARD VALIDATION PASSED")

    return 0


if __name__ == "__main__":

    sys.exit(main())
