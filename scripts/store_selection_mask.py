from _bootstrap import add_repo_src_to_path
add_repo_src_to_path()

from cdaprod_blender.constants import MASK_ATTRIBUTE_NAME
from cdaprod_blender.masks import store_selected_faces

count = store_selected_faces(MASK_ATTRIBUTE_NAME)
print(f"Stored {count} selected faces in {MASK_ATTRIBUTE_NAME!r}.")
