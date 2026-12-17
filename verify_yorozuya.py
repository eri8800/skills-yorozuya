"""Offline byte-for-byte comparison. Run this trusted copy outside the candidate."""
from pathlib import Path
import hashlib,sys
known={
    "0.8.7 beta": {
    ".gitignore": "ea4e54ae30bd14bd830fe97a2fd86c163fc802085362e9f6ab55f89c8f0b8848",
    "LICENSE": "82839fcb89ff6c1107d543d4aebcd1eda623a00520c44081495e94de45f35457",
    "README.md": "9ecd60a22850a105aab653253adc802324415a4e45eb646542a0ba49066293cb",
    "SKILL.md": "e8038396419f47f6397b253665369a328a5792e7f3582159860293a1e2757b69",
    "使用说明.md": "71d8f542a360ad0c47ce9c87d58adff78171b37a04b0bbf57822f946efbb654d",
    "agents/openai.yaml": "b2d6e82864e0ed8e0c73a54c859bed209ae7781fb8bde386f8c843f412d4537a",
    "references/discovery.md": "df1e562b865e9194cd03758417a4a0509433080a812b2d3a125967b11215b8dc",
    "references/improve.md": "0b46ed7bc89ae37672afb627a920c609d5c746abc340a63a05c015e4d848602b",
    "references/memory.md": "760225e9a1a08868fce4a67863aa00d567ceee99226f1d7e10ef27eddeffb9d8",
    "references/start.md": "56e1ca29e2e6bc6abbdc15cb841e31980635076b75e45f3f6a4b352106c1c5e9",
    "references/talk.md": "1fc2ce3b332dc502c4f84228ae72d1afb582100fab7171f4ac571bca01b0329c",
    "references/tools.md": "9f53e9fc509d82ba23419a6c37fc910fd790cfb0c950ed1593c0189c88d030f0",
    "scripts/compare.py": "5db9b7a6b339d90113141e1ceaf2502ff4782110077d7969e96af57364b23ad2",
    "scripts/guide.py": "0844a45cff612853b9e22efdb653af8ca2880f678d7e1226cecf26576077bb6e",
    "scripts/memory.py": "42c058e3d12745442961c89f85eb85996d301089c2595341c06d61e321b07d68",
    "tests/route_cases.py": "2d1588a6c1849ef65bf9a35478a99e4483bd10191f43195e98b886d4c74b017d",
    "tests/smoke.py": "815bb194b5c5cac1737375cecb61253bdc827ebee8b6f436b2d67f0cfee10594",
    "tests/try.md": "a43d5149d3a7bc92cd97b63f8d04ddfeab585dd9040d1ad35a34e13a537e93b8"
},
    "0.8.6 beta": {
        ".gitignore": "ea4e54ae30bd14bd830fe97a2fd86c163fc802085362e9f6ab55f89c8f0b8848",
        "agents/openai.yaml": "b2d6e82864e0ed8e0c73a54c859bed209ae7781fb8bde386f8c843f412d4537a",
        "LICENSE": "82839fcb89ff6c1107d543d4aebcd1eda623a00520c44081495e94de45f35457",
        "README.md": "a2820981a5681b67b3ca4f52e7e3d9f3c529c344634ef7517b81dbcc6e8048b8",
        "references/discovery.md": "df1e562b865e9194cd03758417a4a0509433080a812b2d3a125967b11215b8dc",
        "references/improve.md": "0b46ed7bc89ae37672afb627a920c609d5c746abc340a63a05c015e4d848602b",
        "references/memory.md": "760225e9a1a08868fce4a67863aa00d567ceee99226f1d7e10ef27eddeffb9d8",
        "references/start.md": "924cb626fca84e5481fadda9790056b1ce9c88e07c342ab45e8190959b74527c",
        "references/talk.md": "1fc2ce3b332dc502c4f84228ae72d1afb582100fab7171f4ac571bca01b0329c",
        "references/tools.md": "9f53e9fc509d82ba23419a6c37fc910fd790cfb0c950ed1593c0189c88d030f0",
        "scripts/compare.py": "5db9b7a6b339d90113141e1ceaf2502ff4782110077d7969e96af57364b23ad2",
        "scripts/guide.py": "ceea86550372c40cff76e634adc971ea4d366eb067c6910122ea5cc0fa87e23f",
        "scripts/memory.py": "42c058e3d12745442961c89f85eb85996d301089c2595341c06d61e321b07d68",
        "SKILL.md": "eb727127c831da3369319f43b22e0813daec77cb295101f489c59a0b562c1397",
        "tests/route_cases.py": "2d1588a6c1849ef65bf9a35478a99e4483bd10191f43195e98b886d4c74b017d",
        "tests/smoke.py": "815bb194b5c5cac1737375cecb61253bdc827ebee8b6f436b2d67f0cfee10594",
        "tests/try.md": "436f91b8f81fe6e28d99b5ce5bc1f9d097bbb626b2c5013de5002a98af729b47",
        "使用说明.md": "56a89033c07836b9fd85371d2688317d8c4c07a96d16d2f58a656e50de66455b"
    },
    "0.8.5 beta": {
        ".gitignore": "ea4e54ae30bd14bd830fe97a2fd86c163fc802085362e9f6ab55f89c8f0b8848",
        "agents/openai.yaml": "5ebbe68e4763671ffe2c4c525d70034e3f7593866a8d40c620d08758cae01207",
        "LICENSE": "82839fcb89ff6c1107d543d4aebcd1eda623a00520c44081495e94de45f35457",
        "README.md": "f7fa59048457fac92afbbe37ef3a876505eea0b2decf3869bc66e86f9248ebeb",
        "references/discovery.md": "df1e562b865e9194cd03758417a4a0509433080a812b2d3a125967b11215b8dc",
        "references/improve.md": "0b46ed7bc89ae37672afb627a920c609d5c746abc340a63a05c015e4d848602b",
        "references/memory.md": "760225e9a1a08868fce4a67863aa00d567ceee99226f1d7e10ef27eddeffb9d8",
        "references/start.md": "d2f645f31f96bee48c8f474e9b895ef7a58b6cd91ed7c4a2242df616f1a48b60",
        "references/talk.md": "9a587a46d94ae7de3d5cc00973c9ff0f026114e0bbab3c75225f65620fb581f1",
        "references/tools.md": "9f53e9fc509d82ba23419a6c37fc910fd790cfb0c950ed1593c0189c88d030f0",
        "scripts/compare.py": "5db9b7a6b339d90113141e1ceaf2502ff4782110077d7969e96af57364b23ad2",
        "scripts/guide.py": "9c592281012612c25c4c724f761ceeaf45b9ea050468348d2740b1fe48062c73",
        "scripts/memory.py": "42c058e3d12745442961c89f85eb85996d301089c2595341c06d61e321b07d68",
        "SKILL.md": "9ab5e5f085d9f227fe2e64de65eacc752eb52e89ab93655d9b04dd89742c4cfa",
        "tests/route_cases.py": "2d1588a6c1849ef65bf9a35478a99e4483bd10191f43195e98b886d4c74b017d",
        "tests/smoke.py": "815bb194b5c5cac1737375cecb61253bdc827ebee8b6f436b2d67f0cfee10594",
        "tests/try.md": "317329497e860248658ecdaf678726f8986aa4d097bfaa70fc2ac71f0bcab22e",
        "使用说明.md": "a30b81a27fbf1f0ea84ec692d3a416a5eb7b425eb561f2e41a0afadd16a56cea"
    }
}
launch=len(sys.argv)==4 and sys.argv[2]=="--launch"
if launch and sys.argv[3].strip().casefold() not in ("万事屋","yorozuya","$yorozuya"):
    raise SystemExit("Unknown skill name")
if not launch and len(sys.argv)!=2:raise SystemExit("Usage: python -I verify_yorozuya.py PATH_TO_SKILL")
root=Path(sys.argv[1])
if not root.is_dir() or root.is_symlink():raise SystemExit("Invalid folder")
if any(p.is_symlink() for p in root.rglob("*")):raise SystemExit("Unexpected symlink")
for name,expected in known.items():
    if all((root/p).is_file() and not (root/p).is_symlink() and (root/p).resolve().is_relative_to(root.resolve()) and (root/p).stat().st_size<1000000 and hashlib.sha256((root/p).read_bytes()).hexdigest()==digest for p,digest in expected.items()):
        extras=[p for p in root.rglob("*") if p.is_symlink() or (p.is_file() and p.relative_to(root).as_posix() not in expected)]
        if extras:raise SystemExit("Unexpected extra files. Inspect separately.")
        if launch:
            if name!="0.8.7 beta":raise SystemExit("Version mismatch")
            entry=(root/"SKILL.md").read_bytes()
            if hashlib.sha256(entry).hexdigest()!=expected["SKILL.md"]:raise SystemExit("Entry changed")
            sys.stdout.buffer.write(entry)
        else:
            print("MATCH",name,len(expected))
        break
else:raise SystemExit("No exact match. Incomplete, modified, or another release.")
