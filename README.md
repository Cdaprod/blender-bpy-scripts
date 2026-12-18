<!-- cdaprod:branding:start -->
<p align="center">
  <img src="https://raw.githubusercontent.com/Cdaprod/Cdaprod/main/assets/branding/logo.svg#gh-light-mode-only" alt="Cdaprod/" width="80%">
  <img src="https://raw.githubusercontent.com/Cdaprod/Cdaprod/main/assets/branding/logo-dark.svg#gh-dark-mode-only" alt="Cdaprod/" width="80%">
</p>
<!-- cdaprod:branding:end -->

# blender-bpy-scripts

Reusable Blender `bpy` tooling for procedural Geometry Nodes workflows.

Primary tools:

- **Voronoi Surface** — cellular / cracked / irregular surface displacement.
- **Black Diamond Facets** — low-poly faceted / triangulated surface treatment.
- **Selection Mask** — store current Edit Mode face selection as a persistent Boolean face attribute.
- **GN Debugger** — inspect node groups, sockets, links, modifiers, and mesh attributes.
- **Idempotent installers** — rerunning scripts updates/reuses named node groups and modifiers instead of creating `.001`, `.002`, etc.

Target: Blender 5.2 LTS, with compatibility-minded helpers for Blender 4.x/5.x.

## Repository layout

```text
blender-bpy-scripts/
├── README.md
├── LICENSE
├── Makefile
├── pyproject.toml
├── .gitignore
├── addon/
│   └── cdaprod_geometry_tools/
│       ├── __init__.py
│       ├── operators.py
│       ├── panel.py
│       └── properties.py
├── src/
│   └── cdaprod_blender/
│       ├── __init__.py
│       ├── constants.py
│       ├── context.py
│       ├── geometry_nodes.py
│       ├── masks.py
│       ├── modifiers.py
│       ├── nodes/
│       │   ├── __init__.py
│       │   ├── black_diamond.py
│       │   └── voronoi.py
│       └── debug/
│           ├── __init__.py
│           └── dump.py
├── scripts/
│   ├── install_all.py
│   ├── install_voronoi.py
│   ├── install_black_diamond.py
│   ├── store_selection_mask.py
│   ├── clear_selection_mask.py
│   ├── dump_active_geometry_nodes.py
│   └── uninstall_generated_tools.py
├── examples/
│   └── README.md
└── tests/
    └── test_constants.py
```

## Fastest use inside Blender

1. Open Blender.
2. Select a mesh.
3. Open **Scripting**.
4. Open `scripts/install_all.py`.
5. Run Script.

This creates two independent Geometry Nodes modifiers:

- `CDA Voronoi Surface`
- `CDA Black Diamond Facets`

Both have native modifier-panel sliders.

### Selective application

1. Select the mesh.
2. `Tab` into Edit Mode.
3. Select the faces you want affected.
4. Run `scripts/store_selection_mask.py`.
5. Both generated node groups read the persistent face attribute:

```text
cda_surface_mask
```

If the mask does not exist, the generated modifiers default to affecting the whole mesh.

## Important concepts

### Voronoi and Black Diamond are separate tools

Voronoi:

```text
Position
  -> Voronoi
  -> Map Range
  -> Normal * Height
  -> Set Position
```

Black Diamond:

```text
Mesh
  -> Subdivide
  -> Triangulate
  -> randomized position field
  -> Set Position
  -> Shade Flat
```

### No Realize Instances

Neither core tool uses instances. `Realize Instances` is intentionally absent.

### No generated Grid

Both tools operate directly on `Group Input -> Geometry`. They do not create a disconnected `Grid`.

### Modifier sliders

The Python scripts expose group-interface sockets. Blender automatically renders them as modifier controls.

## Running from a terminal

Blender must provide `bpy`.

```bash
blender your-file.blend --python scripts/install_all.py
```

Or launch Blender and run the scripts from the Scripting workspace.

## Add-on mode

For a persistent UI:

1. Zip the `addon/cdaprod_geometry_tools` directory.
2. In Blender: **Edit -> Preferences -> Add-ons -> Install from Disk**.
3. Enable **CDAProd Geometry Tools**.

The add-on adds a panel in:

```text
3D View -> Sidebar -> CDAProd
```

with buttons for:

- Install / Update Voronoi
- Install / Update Black Diamond
- Store Selection Mask
- Clear Selection Mask
- Dump GN State

## Safety / performance

Subdivision grows fast. The generated controls intentionally cap subdivision.

Start with:

- Voronoi subdivision: `0-2`
- Diamond subdivision: `0-2`
- depth: small relative values

Do not jump straight to very high subdivision levels on CAD imports.

## Development

```bash
make tree
make test
```

`pytest` only tests pure-Python pieces. Blender-specific scripts must be executed by Blender.

## License

MIT.
