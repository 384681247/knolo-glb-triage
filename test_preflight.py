import unittest
from preflight import check,encode,fixture,examples
class Tests(unittest.TestCase):
    def assert_rule(self,data,rule):
        self.assertIn(rule,{v["rule"] for v in check(data)})
    def test_valid_reference(self): self.assertEqual(check(encode(fixture())),[])
    def test_truncated(self): self.assert_rule(examples()["short-transfer"],"GLB-C01")
    def test_external(self): self.assert_rule(examples()["external-texture"],"GLB-T02")
    def test_uv(self): self.assert_rule(examples()["missing-uv-set"],"GLB-U03")
    def test_invalid_texture(self):
        obj=fixture();obj["materials"][0]["pbrMetallicRoughness"]["baseColorTexture"]["index"]=99
        self.assert_rule(encode(obj),"GLB-T02")
    def test_invalid_image(self):
        obj=fixture();obj["textures"][0]["source"]=99
        self.assert_rule(encode(obj),"GLB-T02")
    def test_transform_override(self):
        obj=fixture();obj["materials"][0]["pbrMetallicRoughness"]["baseColorTexture"]["extensions"]={"KHR_texture_transform":{"texCoord":2}}
        self.assert_rule(encode(obj),"GLB-U03")
    def test_unknown_required(self):
        obj=fixture();obj["extensionsRequired"]=["TEST_unknown"]
        self.assert_rule(encode(obj),"UNVERIFIED_EXTENSION")
    def test_missing_uv_accessor(self):
        obj=fixture();obj["accessors"]=[]
        self.assert_rule(encode(obj),"GLB-U03")
    def test_magic(self): self.assert_rule(b"fail"+encode(fixture())[4:],"GLB-C01")
if __name__=="__main__":unittest.main()
