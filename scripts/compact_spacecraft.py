"""Consolidate visual fittings into named spacecraft components, preserving materials."""
import bpy
from mathutils import Matrix


def group(name, parent=None):
    coll=bpy.data.collections.new(name)
    (parent.users_collection[0].children if parent else bpy.context.scene.collection.children).link(coll)
    empty=bpy.data.objects.new(name,None)
    coll.objects.link(empty)
    empty.parent=parent
    empty.empty_display_size=.08
    return empty


def mesh_children(node):
    return [obj for obj in node.children_recursive if obj.type=='MESH']


def merged(parent,name,objects,basis=None):
    """Keep continuous face normals and the applied shape of source meshes."""
    if not objects:
        return None
    bpy.context.view_layer.update()
    dg=bpy.context.evaluated_depsgraph_get()
    verts,faces,materials,indices,smooth,normals=[],[],[],[],[],[]
    space=basis.matrix_world.copy() if basis else Matrix.Identity(4)
    for obj in objects:
        evaluated=obj.evaluated_get(dg)
        mesh=evaluated.to_mesh()
        transform=space.inverted_safe()@obj.matrix_world
        normal_matrix=transform.to_3x3().inverted_safe().transposed()
        off=len(verts)
        verts.extend(transform@v.co for v in mesh.vertices)
        mapped=[]
        for m in obj.data.materials:
            if m not in materials:
                materials.append(m)
            mapped.append(materials.index(m))
        for face in mesh.polygons:
            faces.append([off+i for i in face.vertices])
            indices.append(mapped[face.material_index] if mapped else 0)
            smooth.append(face.use_smooth)
            normals.extend((normal_matrix@mesh.corner_normals[i].vector).normalized() for i in face.loop_indices)
        evaluated.to_mesh_clear()
    result=bpy.data.meshes.new(name)
    result.from_pydata(verts,[],faces)
    result.update()
    for material in materials:
        result.materials.append(material)
    result.polygons.foreach_set('material_index',indices)
    result.polygons.foreach_set('use_smooth',smooth)
    result.normals_split_custom_set(normals)
    obj=bpy.data.objects.new(name,result)
    parent.users_collection[0].objects.link(obj)
    obj.parent=parent
    if basis:
        obj.matrix_world=space
    return obj


def numbered(parent, groups):
    return [merged(parent,f'{parent.name.split()[0]}.{i} {name}',objs)
            for i,(name,objs) in enumerate(groups,1) if objs]


def remove_old(collections, objects):
    for obj in objects:
        bpy.data.objects.remove(obj,do_unlink=True)
    for coll in reversed(collections):
        bpy.data.collections.remove(coll)
