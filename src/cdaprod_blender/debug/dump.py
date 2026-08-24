from ..context import active_mesh_object


def _socket_value(socket):
    if not hasattr(socket, "default_value"):
        return "<no default>"

    value = socket.default_value
    try:
        return tuple(value)
    except TypeError:
        return value


def dump_active_geometry_nodes():
    obj = active_mesh_object()

    print("=" * 80)
    print(f"OBJECT: {obj.name}")
    print(f"MODE:   {obj.mode}")
    print(f"DIMS:   {tuple(obj.dimensions)}")
    print("=" * 80)

    print("\nATTRIBUTES")
    for attr in obj.data.attributes:
        print(
            f"- {attr.name}: domain={attr.domain} type={attr.data_type} "
            f"len={len(attr.data)}"
        )

    print("\nMODIFIERS")

    for modifier in obj.modifiers:
        print(
            f"- {modifier.name}: type={modifier.type} "
            f"viewport={modifier.show_viewport}"
        )

        if modifier.type != "NODES" or modifier.node_group is None:
            continue

        tree = modifier.node_group
        print(f"  TREE: {tree.name}")

        print("  NODES:")
        for node in tree.nodes:
            print(
                f"    {node.name:32} "
                f"type={node.type:18} bl_idname={node.bl_idname}"
            )
            for i, socket in enumerate(node.inputs):
                print(
                    f"      IN[{i:02}] {socket.name:24} "
                    f"value={_socket_value(socket)}"
                )

        print("  LINKS:")
        for link in tree.links:
            print(
                f"    {link.from_node.name}[{link.from_socket.name}] "
                f"-> {link.to_node.name}[{link.to_socket.name}]"
            )
