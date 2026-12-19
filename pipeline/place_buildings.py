"""Blender text-editor tool. Select imported local-origin GLB objects and run.
Only objects that carry the local building library's ENU metadata are changed.
"""
import bpy
from mathutils import Vector

def restore(objects):
    count=0
    for obj in objects:
        enu=obj.get('originENU')
        if enu is None or len(enu)!=3 or not obj.get('translationToCampusGLTF'):continue
        matrix=obj.matrix_world.copy()
        matrix.translation=Vector(tuple(float(z) for z in enu))
        obj.matrix_world=matrix
        count+=1
    bpy.context.view_layer.update()
    return count

if __name__=='__main__':
    placed=restore(list(bpy.context.selected_objects))
    print('Placed in campus model space:',placed)
