from .context import require_bpy


def clear_tree(tree):
    tree.nodes.clear()

    # Rebuild generated interfaces deterministically.
    for item in list(tree.interface.items_tree):
        try:
            tree.interface.remove(item)
        except Exception:
            pass


def ensure_geometry_tree(name):
    bpy = require_bpy()

    tree = bpy.data.node_groups.get(name)
    if tree is None:
        tree = bpy.data.node_groups.new(name, "GeometryNodeTree")

    clear_tree(tree)
    return tree


def new_socket(
    tree,
    name,
    in_out,
    socket_type,
    *,
    default=None,
    min_value=None,
    max_value=None,
    description=None,
):
    sock = tree.interface.new_socket(
        name=name,
        in_out=in_out,
        socket_type=socket_type,
    )

    if default is not None and hasattr(sock, "default_value"):
        sock.default_value = default
    if min_value is not None and hasattr(sock, "min_value"):
        sock.min_value = min_value
    if max_value is not None and hasattr(sock, "max_value"):
        sock.max_value = max_value
    if description and hasattr(sock, "description"):
        sock.description = description

    return sock


def input_socket(node, name):
    sock = node.inputs.get(name)
    if sock is None:
        raise KeyError(
            f"{node.name}: missing input {name!r}; "
            f"available={[s.name for s in node.inputs]}"
        )
    return sock


def output_socket(node, name):
    sock = node.outputs.get(name)
    if sock is None:
        raise KeyError(
            f"{node.name}: missing output {name!r}; "
            f"available={[s.name for s in node.outputs]}"
        )
    return sock


def link(tree, from_node, from_socket_name, to_node, to_socket_name):
    tree.links.new(
        output_socket(from_node, from_socket_name),
        input_socket(to_node, to_socket_name),
    )


def group_io(tree):
    nodes = tree.nodes

    group_in = nodes.new("NodeGroupInput")
    group_in.name = "Group Input"

    group_out = nodes.new("NodeGroupOutput")
    group_out.name = "Group Output"
    group_out.is_active_output = True

    return group_in, group_out


def new_named_boolean_attribute(nodes, attribute_name, location=(0, 0)):
    node = nodes.new("GeometryNodeInputNamedAttribute")
    node.data_type = "BOOLEAN"
    node.location = location
    node.inputs["Name"].default_value = attribute_name
    return node


def boolean_or(nodes, a_socket=None, b_socket=None, location=(0, 0)):
    node = nodes.new("FunctionNodeBooleanMath")
    node.operation = "OR"
    node.location = location
    if a_socket is not None:
        node.inputs[0].default_value = bool(a_socket)
    if b_socket is not None:
        node.inputs[1].default_value = bool(b_socket)
    return node
