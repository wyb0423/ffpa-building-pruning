"""Check the two pruning passes against vanilla, a standalone extension or a playset."""
import argparse
import json
import re
from pathlib import Path

BASE = Path(__file__).resolve().parents[1]
OWNERS = ("private", "government")
HOOKS = {f"ffpa_prune_{owner}_optional_buildings" for owner in OWNERS}
EXTENSION_LIST = "ffpa_prune_techres_optional_buildings"
TOKEN = re.compile(r'#[^\n]*|"(?:\\.|[^"\\])*"|[<>!]?=|[{}]|[^\s{}=#"<>!]+|[<>!]|"')


def read(path):
    return path.read_text(encoding="utf-8-sig")


def meta(root):
    return json.loads(read(root / ".metadata/metadata.json"))


def blocks(path, *, allow_scalars=False):
    """Read outer definitions in order, keeping repeated fields inside each body."""
    tokens, depth = [], 0
    for token in TOKEN.findall(read(path)):
        if token.startswith("#"):
            continue
        assert token != '"', f"unfinished string in {path}"
        tokens.append(token)
        depth += (token == "{") - (token == "}")
        assert depth >= 0, path
        if depth == 0 and len(tokens) == 3:
            assert allow_scalars and tokens[1] == "=", (path, tokens)
            tokens.clear()  # an upstream scalar, e.g. @constant = 1
        elif depth == 0 and token == "}":
            assert tokens[1:3] == ["=", "{"], (path, tokens[:3])
            yield tokens[0], " ".join(tokens[3:-1])
            tokens = []
    assert not depth and not tokens, path


def effective(roots, folder):
    files = {}
    for i, root in enumerate(roots):
        if i:
            for item in meta(root).get("game_custom_data", {}).get("replace_paths", []):
                prefix = item.replace("\\", "/").strip("/")
                if (folder + "/").startswith(prefix + "/"):
                    files.clear()
        for path in (root / folder).glob("*.txt"):
            files[path.name.lower()] = i, path
    return sorted(files.values(), key=lambda pair: (pair[0], pair[1].name.lower()))


def buildings(roots):
    ids = set()
    for _, path in effective(roots, "common/buildings"):
        for raw, _ in blocks(path, allow_scalars=True):
            op, _, key = raw.rpartition(":")
            if op in ("", "REPLACE_OR_CREATE"):
                ids.add(key)
            # An injection cannot create a missing building. Later files can
            # still supply it, so check membership only after the full merge.
            elif op not in ("INJECT", "REPLACE"):
                raise AssertionError((path, raw, "unknown operation"))
    return ids


def definitions(root):
    result = {}
    for path in sorted((root / "common").glob("*/*.txt")):
        for name, body in blocks(path):
            assert name not in result, (path, name)
            result[name] = body
    return result


def coverage(data, extension=False):
    if extension:
        # Older 1.* releases only expose the owner-specific BUILDING effects.
        # Resolve both hooks and reject a call to the newer base's internal helper.
        passes = []
        for owner in OWNERS:
            name = f"REPLACE:ffpa_prune_{owner}_optional_buildings"
            assert data[name] == f"{EXTENSION_LIST} = {{ OWNER = {owner} }}", name
            calls = data[EXTENSION_LIST].replace("$OWNER$", owner)
            target = f"ffpa_prune_{owner}_building_type"
            ids = re.findall(target + r" = \{ BUILDING = (building_[\w-]+) \}", calls)
            assert len(ids) == len(set(ids)) == 28, (name, target, ids)
            assert calls == " ".join(f"{target} = {{ BUILDING = {key} }}" for key in ids), name
            passes.append(ids)
        assert passes[0] == passes[1], "extension passes have different building order"
        return set(passes[0])

    assert data["ffpa_prune_building_type"] == (
        "every_scope_state = { if = { limit = { any_scope_building = { is_building_type = $BUILDING$ "
        "ffpa_is_prunable_$OWNER$_building = yes } } ROOT = { set_variable = ffpa_$OWNER$_building_pruned_this_run } "
        "remove_building = $BUILDING$ } }"
    )
    helper = "ffpa_prune_vanilla_buildings"
    ids = re.findall(r"ffpa_prune_building_type = \{ BUILDING = (building_[\w-]+) OWNER = \$OWNER\$ \}", data[helper])
    assert len(ids) == len(set(ids)) == 44, (helper, ids)
    calls = " ".join(f"ffpa_prune_building_type = {{ BUILDING = {key} OWNER = $OWNER$ }}" for key in ids)
    assert data[helper] == calls, helper
    for owner in OWNERS:
        prefix = "ffpa_prune_" + owner
        name = prefix + "_buildings"
        flag = f"ffpa_{owner}_building_pruned_this_run"
        notification = f"ffpa_{owner}_buildings_pruned_notification"
        assert data[prefix + "_building_type"] == (
            f"ffpa_prune_building_type = {{ BUILDING = $BUILDING$ OWNER = {owner} }}"
        ), prefix
        assert data[name] == (
            f"remove_variable = {flag} {helper} = {{ OWNER = {owner} }} {prefix}_optional_buildings = yes "
            f"if = {{ limit = {{ has_variable = {flag} }} post_notification = {notification} "
            f"remove_variable = {flag} }}"
        ), name
        assert "notification_type = toast" in data[notification]
        assert data[prefix + "_optional_buildings"] == (
            f"if = {{ limit = {{ always = no }} set_variable = {flag} }}"
        )
    return set(ids)


def check_controls(data):
    ensure = "ffpa_ensure_building_pruning"
    journal = "je_ffpa_building_pruning"
    assert f"NOT = {{ has_journal_entry = {journal} }}" in data[ensure]
    assert data[ensure].count("add_journal_entry") == 1
    assert "is_player = no NOT = { has_variable = ffpa_ai_building_pruning_initialized }" in data[ensure]
    assert "set_variable = ffpa_ai_building_pruning_initialized" in data[ensure]
    for pulse, hook in (("game_started_after_lobby", "initialize"), ("monthly_pulse_country", "monthly_ensure"),
                        ("half_yearly_pulse_country", "half_yearly")):
        assert data["on_" + pulse] == f"on_actions = {{ ffpa_{hook}_building_pruning }}"
    assert data["ffpa_initialize_building_pruning"] == f"effect = {{ every_country = {{ {ensure} = yes }} }}"
    assert data["ffpa_monthly_ensure_building_pruning"] == f"effect = {{ {ensure} = yes }}"
    scheduled = []
    for owner, op in zip(OWNERS, (">", "<=")):
        active = f"ffpa_{owner}_building_pruning_active"
        scan = f"ffpa_prune_{owner}_buildings = yes"
        button = f"ffpa_toggle_{owner}_building_pruning_button"
        assert data[f"ffpa_is_prunable_{owner}_building"] == (
            "level > 0 occupancy < 0.20 weekly_profit <= 0 is_subsidized = no "
            f"private_ownership_fraction {op} 0.50"
        ), owner
        assert f"set_variable = {active}" in data[ensure]
        assert f"scripted_button = {button}" in data[journal]
        assert "possible = { is_at_war = no }" in data[button]
        assert f"remove_variable = {active} }} else = {{ set_variable = {active} {scan} }}" in data[button]
        scheduled.append(f"if = {{ limit = {{ is_at_war = no has_variable = {active} }} {scan} }}")
    assert data["ffpa_half_yearly_building_pruning"] == "effect = { " + " ".join(scheduled) + " }"
    keys = []
    for lang in ("english", "simp_chinese"):
        path = BASE / f"localization/{lang}/ffpa_building_pruning_l_{lang}.yml"
        assert path.read_bytes().startswith(b"\xef\xbb\xbf") and read(path).startswith(f"l_{lang}:")
        rows = re.findall(r"(?m)^[ \t]+(\w+):", read(path))
        assert len(rows) == len(set(rows)) == 10, lang
        keys.append(set(rows))
    assert keys[0] == keys[1], keys[0] ^ keys[1]


def check(roots, extension):
    assert not meta(BASE)["relationships"]
    assert len(roots) == len(set(roots)) and BASE in roots, "missing or duplicate mod in load order"
    base = definitions(BASE)
    check_controls(base)
    ids = coverage(base)
    vanilla = buildings(roots[:1])
    assert ids <= vanilla, f"missing vanilla buildings: {sorted(ids - vanilla)}"
    targets = {f"ffpa_prune_{owner}_building_type" for owner in OWNERS}
    expected = {name: [(roots.index(BASE), name)] for name in HOOKS | targets | {"ffpa_prune_building_type"}}
    if extension:
        assert extension in roots, "missing extension in load order"
        assert roots.index(BASE) < roots.index(extension), "the extension must follow the base"
        dependencies = meta(extension)["relationships"]
        assert len(dependencies) == 2 and {r["id"] for r in dependencies if r["rel_type"] == "dependency"} == {
            meta(BASE)["id"], "tech.res"
        }
        assert any(meta(root)["id"] == "tech.res" for root in roots[1:roots.index(extension)]), "missing Tech & Res"
        extra = definitions(extension)
        assert set(extra) == {EXTENSION_LIST, *("REPLACE:" + name for name in HOOKS)}, (
            "extension must only define its shared helper and replace both hooks"
        )
        added = coverage(extra, extension=True)
        assert not ids & added, ids & added
        ids.update(added)
        expected[EXTENSION_LIST] = [(roots.index(extension), EXTENSION_LIST)]
        for name in HOOKS:
            expected[name].append((roots.index(extension), "REPLACE:" + name))
    actual = {name: [] for name in expected}
    for i, path in effective(roots, "common/scripted_effects"):
        if "ffpa_prune_" in read(path):
            for raw, _ in blocks(path, allow_scalars=True):
                name = raw.split(":")[-1]
                if name in expected:
                    actual[name].append((i, raw))
    assert actual == expected, (actual, expected)
    missing = ids - buildings(roots)
    assert not missing, sorted(missing)
    print(f"PASS {len(ids)} buildings, private/government order, hooks, lifecycle and localization")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--game-root", type=Path, required=True)
    parser.add_argument("--extension-root", type=Path)
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--load-order", type=Path)
    group.add_argument("--techres-root", type=Path)
    args = parser.parse_args()
    if not __debug__:
        parser.error("Run without -O to enable checks.")
    extension = args.extension_root.resolve() if args.extension_root else None
    if args.load_order:
        mods = [Path(row["path"]).resolve() for row in json.loads(read(args.load_order))["enabledMods"]]
    else:
        if bool(extension) != bool(args.techres_root):
            parser.error("For an isolated extension test, specify both --techres-root and --extension-root.")
        mods = [args.techres_root.resolve(), BASE, extension] if extension else [BASE]
    check([args.game_root.resolve(), *mods], extension)
