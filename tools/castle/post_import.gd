@tool
extends EditorScenePostImport
## import_script/path of the models of Valroche, assets/castle/city/*.glb and the trees beside it.

const Lods := preload("res://tools/castle/lods.gd")


func _post_import(scene: Node) -> Object:
	var file := get_source_file().get_file().get_basename()
	var tree := file.begins_with("tree_") or file in ["fir", "cliff_thorn", "bush_a", "bush_b", "hedge"]
	var holders := scene.find_children("*", "MeshInstance3D", true, false)
	for holder: MeshInstance3D in holders:
		if holder.mesh is ArrayMesh:
			holder.mesh = Lods.thinned(holder.mesh, Lods.TREE_MARGIN if tree else Lods.MARGIN)
	return scene
