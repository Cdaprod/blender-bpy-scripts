from _bootstrap import add_repo_src_to_path
add_repo_src_to_path()

from cdaprod_blender.constants import MASK_ATTRIBUTE_NAME
from cdaprod_blender.masks import clear_mask

removed = clear_mask(MASK_ATTRIBUTE_NAME)
print(
    f"{'Removed' if removed else 'No'} mask attribute "
    f"{MASK_ATTRIBUTE_NAME!r}."
)
