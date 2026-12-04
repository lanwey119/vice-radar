"""Original aged-brass surface bolt geometry for a close-up film prop."""
import math
import bpy


def build(c):
    """Build the film prop in world space; door_parts are ready for parenting."""
    br, fe, dk, ni = (c.mat[k] for k in ("brass", "iron", "dark", "nickel"))
    door_parts, strike_parts = [], []

    def block(n, p, d, m, b=.001, bucket=door_parts):
        o = c.cube(n, p, d, m, bevel=b)
        if bucket is not None:
            bucket.append(o)
        return o

    def rod(n, p, r, length, m, axis="Y", bucket=door_parts):
        o = c.cyl(n, p, r, length, m, axis=axis)
        if bucket is not None:
            bucket.append(o)
        return o

    def mount(n, pieces, x, y, z, turn):
        rod(n + " counterbore", (x, y + .0013, z), .0083, .0036, dk, bucket=pieces)
        rod(n + " domed brass head", (x, y - .0014, z), .0065, .0038, br, bucket=pieces)
        slot = block(n + " slot", (x, y - .00341, z), (.0094, .0007, .00127),
                     dk, .00026, pieces)
        slot.rotation_euler.y = turn

    # Escutcheon: beveled old casting, with an inset graphite seam and rolled lip.
    block("Bolt / backplate shadow gasket", (.310, -.0435, 1.190), (.272, .006, .075), dk, .0034)
    block("Bolt / cast brass backplate", (.310, -.0495, 1.190), (.268, .012, .072), br, .0052)
    block("Bolt / burnished upper lip", (.309, -.0557, 1.222), (.230, .0015, .0015), ni, .0006)
    block("Bolt / tarnished lower edge", (.313, -.0557, 1.155), (.211, .0013, .0015), fe, .0005)
    for i, (x, z, angle) in enumerate(((.184, 1.213, -.3), (.184, 1.167, .8),
                                      (.435, 1.213, 1.5), (.435, 1.167, .35))):
        mount("Bolt / plate screw %02d" % (i + 1), door_parts, x, -.0565, z, angle)

    # Object-space groups allow the guides, backing, and strike to stay put as the bar moves.
    for i, x in enumerate((.228, .408)):
        label = "Bolt / guide %s " % ("A" if i == 0 else "B")
        block(label+"foot", (x, -.0614, 1.190), (.037, .016, .055), fe, .0027)
        block(label+"upper brass jaw", (x, -.077, 1.2085), (.036, .037, .011), br, .0025)
        block(label+"lower brass jaw", (x, -.077, 1.1715), (.036, .037, .011), br, .0025)
        block(label+"outer strap", (x, -.0951, 1.190), (.036, .0083, .037), br, .0033)
        block(label+"cast ridge", (x, -.0997, 1.190), (.021, .0024, .032), br, .0010)
        block(label+"wear line", (x, -.10095, 1.201), (.026, .0007, .0011), ni, .0003)

    # Jamb strike is not door-parented. Dark mouth/visible metal rims are scene dressing.
    block("Strike / seam", (.550, -.053, 1.190), (.060, .006, .080), dk, .0038, strike_parts)
    block("Strike / brass jamb plate", (.550, -.060, 1.190), (.057, .013, .077), br, .0048, strike_parts)
    block("Strike / mottled receiver", (.547, -.0765, 1.190), (.035, .031, .048), fe, .0047, strike_parts)
    block("Strike / dark mouth", (.533, -.0927, 1.190), (.019, .0033, .023), dk, .0031, strike_parts)
    block("Strike / upper rolled edge", (.547, -.0924, 1.2095), (.040, .005, .0064), br, .0025, strike_parts)
    block("Strike / lower rolled edge", (.547, -.0924, 1.1705), (.039, .005, .0064), br, .0025, strike_parts)
    block("Strike / far rolled edge", (.566, -.0924, 1.190), (.0052, .0051, .035), br, .0020, strike_parts)
    for i, z in enumerate((1.218, 1.162)):
        mount("Strike / screw %02d" % (i+1), strike_parts, .55, -.0672, z, (.28, -.9)[i])

    bolt = bpy.data.objects.new("Bolt / +X closed, -X open", None)
    bpy.context.scene.collection.objects.link(bolt)
    bolt.empty_display_type, bolt.empty_display_size = "PLAIN_AXES", .033
    # Keep pivot at origin so its x channel is literally zero or minus travel.
    door_parts.append(bolt)
    moving = []
    rod("Bolt / aged sliding bar", (.345, -.078, 1.190), .0120, .404, br, "X", moving)
    rod("Bolt / heel ferrule", (.1525, -.078, 1.190), .0141, .0160, fe, "X", moving)
    rod("Bolt / polished nose", (.5425, -.078, 1.190), .0117, .014, ni, "X", moving)
    block("Bolt / brushed bar face", (.322, -.0887, 1.191), (.282, .0043, .0105),
          br, .0017, moving)
    block("Bolt / polished top gleam", (.328, -.0895, 1.1962), (.206, .0011, .0010),
          ni, .0004, moving)
    # Pull projection reads distinctly in silhouette instead of hiding in the plate.
    rod("Bolt / pull shank", (.329, -.102, 1.190), .0069, .039, fe, "Y", moving)
    rod("Bolt / knurled brass pull collar", (.329, -.118, 1.190), .0166, .015, br, "Y", moving)
    rod("Bolt / loose warm face", (.329, -.1265, 1.190), .0136, .0037, br, "Y", moving)
    rod("Bolt / circular worn highlight", (.329, -.129, 1.190), .0062, .0013, ni, "Y", moving)
    for j in range(14):
        a = 2*math.pi*j/14
        x, z = .329 + .0158*math.cos(a), 1.190 + .0158*math.sin(a)
        tooth = block("Bolt / pull-grip scallop %02d" % j, (x, -.1201, z),
                      (.0029, .012, .0019), br, .00065, moving)
        tooth.rotation_euler.y = -a
    for o in moving:
        o.parent = bolt
    return {"bolt": bolt, "knob": None, "door_parts": door_parts, "strike_parts": strike_parts}
