"""Optional Blender-only overlays paired with the referenced SVG diagrams."""
import bpy
from mathutils import Vector, Quaternion


def paths(model):
    if model=='CSST':
        return [
            ('Incidence to the survey camera',[
              [(-.39,0,7.52),(-.39,.15,1.0),(0,1.02,3.10),(0,1.31,2.16),(0,1.16,.32),(1.04,.61,-.72)],
              [(.39,0,7.52),(.39,.15,1.0),(0,1.02,3.10),(0,1.31,2.16),(0,1.16,.32),(1.04,.61,-.72)]]),
        ]
    if model=='EP':
        ox,oy=.262,.737
        offset=Vector((ox,oy,.815))
        q=Vector((0,0,1)).rotation_difference(Vector((ox*.26,.44,1)).normalized())
        wxt=[[offset+q@Vector((s*.09,-.015,z)) for z in (.64,.298)]
               +[offset+q@Vector((.018,.018,-.072))] for s in [-1,1]]
        fxt=[[(-.258+s*.152,0,1.43),(-.258+s*.152,0,.817),(-.258+s*.143,0,.65),
               (-.258,0,-.755),(-.258,0,-.784)] for s in [-1,1]]
        return [('One WXT module',wxt),('One FXT module',fxt)]
    if model=='MUST':
        return [('Primary, secondary, corrector and fiber plane',[
            [(s*2.69,0,7.32),(s*2.69,0,.095),(s*.91,0,6.08),(s*.38,0,.44),(s*.16,0,-1.51),(0,0,-1.94)]
            for s in [-1,1]])]
    if model=='JUST':
        incoming=[[(s*1.68,0,5.22),(s*1.68,0,.070),(s*.46,0,4.39),(0,0,.69)] for s in [-1,1]]
        return [('Primary to the fold mirror',incoming),
                ('Alternate Nasmyth outputs',[[(-3.92,0,.69),(0,0,.69),(3.92,0,.69)]])]
    if model=='DESI':
        return [('Mayall mirror to DESI focal plate',[
            [(s*1.72,0,11.87),(s*1.72,0,.070),(s*.44,0,8.691),(s*.28,0,10.50),(0,0,11.02)]
            for s in [-1,1]])]
    return [('Primary, corrector and CCD plane',[
        [(s*1.06,0,5.26),(s*1.06,0,-1.146),(s*.42,0,3.01),(s*.21,0,4.38),(0,0,4.756)]
        for s in [-1,1]])]


def add_guide(scene, model):
    title='Optical guide | toggle in Blender'
    if scene.collection.children.get(title):
        return
    coll=bpy.data.collections.new(title)
    scene.collection.children.link(coll)
    coll.hide_render=True
    radius={'CSST':.014,'EP':.0023,'MUST':.019,'JUST':.018,'DESI':.017,'WFST':.009}[model]
    colors=[(.055,.48,.92),(.96,.42,.12)]
    for i,(name,tracks) in enumerate(paths(model)):
        curve=bpy.data.curves.new(name,'CURVE')
        curve.dimensions='3D'
        curve.bevel_depth=radius
        curve.bevel_resolution=2
        curve.resolution_u=1
        mat=bpy.data.materials.new(name)
        rgb=colors[i]
        mat.diffuse_color=(*rgb,1)
        bsdf=mat.node_tree.nodes.get('Principled BSDF')
        bsdf.inputs['Emission Color'].default_value=(*rgb,1)
        bsdf.inputs['Emission Strength'].default_value=.7
        curve.materials.append(mat)
        for route in tracks:
            spline=curve.splines.new('POLY')
            spline.points.add(len(route)-1)
            for point,xyz in zip(spline.points,route):
                point.co=(*xyz,1)
        obj=bpy.data.objects.new(name,curve)
        obj['Guide']='Schematic reference path. Use the SVG for component identification.'
        coll.objects.link(obj)
    for layer in scene.view_layers:
        layer.layer_collection.children[title].hide_viewport=True
