"""What kinds of files do, in plain words: for the Effect line in the installer."""
import os
import re

TOOL, NOTHING = 'tool', 'nothing'       # does nothing in the game by itself / nothing at all

# (pattern for the path inside the mod, name, what it does, TOOL / NOTHING / ''). The first one that fits counts.
KINDS = [(re.compile(p, re.I), name, text, flag) for p, name, text, flag in (
    (r'^dyndolod/.*\.patch$', 'DynDOLOD patch', 'DynDOLOD.exe reads it when you generate LOD, and builds the change into its own plugin. Without '
     'DynDOLOD it does nothing.', TOOL),
    (r'\.patch$', 'Patch file', 'Instructions for a modding tool. The game doesn\'t read it.', TOOL),
    (r'^(?:calientetools|tools/bodyslide)/|\.(?:osp|osd)$', 'BodySlide files', 'You see it after you build the outfit or body in BodySlide.', TOOL),
    (r'^(?:nemesis_engine|pandora_engine|tools/generatefnis_for_users)/', 'Animation tool files', 'Work after you run Nemesis, Pandora or FNIS again.', TOOL),
    (r'\.es[pm]$', 'Plugin', 'Loads with the game and changes or adds things in it. Gets a place in your load order.', ''),
    (r'\.esl$', 'Light plugin', 'Loads with the game and changes or adds things in it. Doesn\'t count towards the limit of 254 plugins.', ''),
    (r'\.bsa$', 'Archive', 'Models, textures, sounds or scripts in one file. Loads with the plugin of the same name.', ''),
    (r'_kid\.ini$', 'KID rules', 'Put keywords on items when the game starts. Needs Keyword Item Distributor.', ''),
    (r'_distr\.ini$', 'SPID rules', 'Give spells, items or outfits to people when the game starts. Needs Spell Perk Item Distributor.', ''),
    (r'_swap\.ini$', 'Swap rules', 'Replace objects in the world with others. Needs Base Object Swapper.', ''),
    (r'_flm\.ini$', 'FormList rules', 'Add things to the game\'s lists. Needs FormList Manipulator.', ''),
    (r'(?:^|/)skypatcher/', 'SkyPatcher rules', 'Change things when the game starts, without a plugin. Needs SkyPatcher.', ''),
    (r'^skse/plugins/[^/]+\.dll$', 'SKSE plugin', 'Adds new functions to the game. Needs SKSE, and has to fit your game version.', ''),
    (r'\.pdb$', 'Debug file', 'Helps the author read crash logs. Changes nothing.', NOTHING),
    (r'^lightplacer/', 'Light Placer files', 'Add lights to objects. Needs Light Placer.', ''),
    (r'^mcm/', 'MCM files', 'A page in the game\'s mod menu, or its settings. Needs MCM Helper.', ''),
    (r'^skse/.*\.(?:ini|json|toml|yaml|yml|txt)$', 'Settings', 'Settings for an SKSE mod.', ''),
    (r'^interface/translations/', 'Translation', 'The words in a mod\'s menu, in one language.', ''),
    (r'^skse/plugins/version[^/]*\.(?:bin|csv)$', 'Address Library', 'Lets SKSE plugins find their way in your game version.', ''),
    (r'\.jslot$', 'Character presets', 'Faces and bodies to pick in RaceMenu.', ''),
    (r'^mapmarkers/', 'Map markers', 'Icons on the map. Need CoMAP.', ''),
    (r'^shaders/|\.(?:hlsli?|fxh?|cso)$', 'Shaders', 'How light and materials are drawn. Need the shader mod they\'re made for.', ''),
    (r'^meshes/.*(?:animationreplacer|animations?)/.*\.(?:json|txt)$', 'Animation rules', 'Say when an animation plays.', ''),
    (r'^(?:meshes|skse)/.*\.xml$', 'Physics settings', 'How hair, cloth or bodies move. Need a physics mod such as Faster HDT-SMP or CBPC.', ''),
    (r'\.pas$|^edit scripts/', 'xEdit scripts', 'Only for SSEEdit. The game doesn\'t read them.', TOOL),
    (r'\.(?:bik|bk2)$', 'Video', 'Plays in the game.', ''),
    (r'^(?:interface|prismaui)/|\.swf$', 'Menu files', 'Change how menus or the HUD look and work.', ''),
    (r'^meshes/(?:dyndolod|lod)/|_lod(?:_\d+)?\.nif$', 'Distant models', 'Simple versions for far away. LOD tools like DynDOLOD or LODLite build your distant land with them.', ''),
    (r'\.(?:btr|bto|btt|lst|lod)$', 'Built distant land', 'Mountains, trees and buildings far away, already built by a LOD tool.', ''),
    (r'\.nif$', 'Models', 'The 3D shape of things. Change how they look.', ''),
    (r'^pbr(?:nifpatcher|textureset)', 'PBR files', 'For PBR materials. Need a shader mod like Community Shaders.', ''),
    (r'^textures/(?:.*/)?(?:dyndolod|lod)/|lod(?:_n)?\.dds$', 'Distant textures', 'For what you see far away. LOD tools like DynDOLOD or LODLite use them.', ''),
    (r'\.dds$', 'Textures', 'The surface pictures on models. Change how things look.', ''),
    (r'\.hkx$', 'Animations', 'How bodies move, or their skeleton.', ''),
    (r'\.tri$', 'Face and body shapes', 'For expressions, or for body sliders in the game.', ''),
    (r'\.(?:wav|xwm|fuz|lip)$', 'Sound', 'Voices, effects or music.', ''),
    (r'\.pex$', 'Scripts', 'The code behind quests, spells and menus. Stays in your save, so don\'t remove it halfway a game.', ''),
    (r'\.psc$|^source/', 'Script source', 'Only for mod authors. The game doesn\'t read it.', NOTHING),
    (r'\.seq$', 'Quest start file', 'Makes the plugin\'s quests start in a running game.', ''),
    (r'(?:readme|license|licence|copying|notices?|changelog|credits|permissions)[^/]*$|\.(?:pdf|md|rtf|html?|docx?|url)$', 'Documentation', 'Something to read. Changes nothing.', NOTHING),
    (r'^fomod/|\.(?:jpg|jpeg|png)$', 'Pictures', 'For the installer or a menu.', ''),
)]


# NOTE: Sorts an option's files by what they do. File names alone don't tell you much, and some files only do something
# in a tool, not in the game.
# More: docs/how-it-was-made/installer.md#what-does-an-option-do
def effects(files):
    """files: paths inside the mod. [(name, how many, what they do, flag)], most important first."""
    n, stems = {}, {os.path.splitext(f)[0].lower() for f in files if f.lower().endswith(('.esp', '.esm', '.esl'))}
    for f in files:
        p = f.replace('\\', '/').strip('/')
        k = next((i for i, x in enumerate(KINDS) if x[0].search(p)), None)
        if k is None:
            ext = os.path.splitext(p)[1].lower()
            if ext == '.ini' and '/' not in p:
                k = ('Game settings', 'Load with the plugin of the same name.' if p[:-4].lower() in stems else
                     'Settings in the game\'s own format, or for a mod that reads this file.', '')
            else:
                k = (f'{ext or "Other"} files', 'The installer doesn\'t say what these do, and this plugin doesn\'t know this kind.', '')
        n[k] = n.get(k, 0) + 1
    known = [(KINDS[k][1], c, KINDS[k][2], KINDS[k][3], k) for k, c in n.items() if isinstance(k, int)]
    other = [(*k[:2], c, k[2]) for k, c in n.items() if not isinstance(k, int)]
    return [x[:4] for x in sorted(known, key=lambda x: x[4])] + [(a, c, b, f) for a, b, c, f in other]


def tools_only(got):
    """Does nothing in the game until a tool uses it."""
    return bool(got) and all(x[3] for x in got) and any(x[3] == TOOL for x in got)
