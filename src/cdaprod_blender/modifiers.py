from .context import active_mesh_object


def ensure_nodes_modifier(obj, modifier_name, node_group):
    modifier = obj.modifiers.get(modifier_name)

    if modifier is None:
        modifier = obj.modifiers.new(
            name=modifier_name,
            type="NODES",
        )

    modifier.node_group = node_group
    modifier.show_viewport = True
    modifier.show_render = True
    return modifier


def remove_generated_duplicates(obj, keep_modifier, group_name, modifier_name):
    for mod in list(obj.modifiers):
        if mod == keep_modifier or mod.type != "NODES":
            continue

        group = mod.node_group
        same_mod_name = mod.name.startswith(modifier_name)
        same_group = bool(group and group.name.startswith(group_name))

        if same_mod_name or same_group:
            obj.modifiers.remove(mod)


def install_modifier(group_name, modifier_name, node_group):
    obj = active_mesh_object()
    mod = ensure_nodes_modifier(obj, modifier_name, node_group)
    remove_generated_duplicates(
        obj,
        keep_modifier=mod,
        group_name=group_name,
        modifier_name=modifier_name,
    )
    return obj, mod
