# Control run. Re-export the accepted suit using its original geometry through the new bench.
# This validates export, lighting and mobile joints. It is not an independent model.
COVERS = 'suit'

def model(K, A, shell, part, w):
    for build in [A.core, A.breastplate, A.back, A.belt]:
        build()
        part(build.__name__)
    for side, joints in A.JOINTS.items():
        A.arm(side, joints)
        part('Arm '+side)
        A.leg(side, joints)
        part('Leg '+side)
