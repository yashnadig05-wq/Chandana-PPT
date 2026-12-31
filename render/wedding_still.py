import sys, os;q=float(sys.argv[1]);out=sys.argv[2];spp=sys.argv[3]
sys.argv=['x',str(int(1920*q)),str(int(1080*q)),spp,'wt','[]'];import os
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'film.py')).read().split("if __name__")[0])
pose(290)
for mx,n in SC:mx.inputs[0].default_value=0
p=Vector((-2.35,10.9,1.62));tg=Vector((.75,15.6,1.18));co.location=p;co.rotation_quaternion=(tg-p).to_track_quat('-Z','Y');cam.lens=30;cam.dof.focus_distance=4.0;cam.dof.aperture_fstop=3.2
s.render.filepath=out;t=time.time();bpy.ops.render.render(write_still=True);print('WED',round(time.time()-t,1))
