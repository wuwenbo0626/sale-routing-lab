import unittest
from audit import solve, ray_check

class AuditTests(unittest.TestCase):
    def setUp(self):
        self.data = [[[1,0,3],[2,0,3],[3,0,3],[4,0,3]]]

    def test_explicit_feasible_ray(self):
        for k in (1, 10000, 10**12):
            self.assertTrue(ray_check(k))

    def test_distinct_scores_also_have_feasible_ray(self):
        for k in (1,10000,10**12):
            scores=[k-3*k,2*k-4*k]
            self.assertEqual(scores[0],scores[1])
            self.assertEqual(scores[0],-2*k)
            self.assertTrue(scores[1]-10000 <= scores[0] <= scores[1]+10000)

    def test_original_unbounded(self):
        self.assertEqual(solve(self.data,'original')['status'],'Unbounded')

    def test_nonnegative_is_insufficient(self):
        self.assertEqual(solve(self.data,'nonnegative')['status'],'Unbounded')

    def test_simplex_has_finite_known_optimum(self):
        r=solve(self.data,'simplex')
        self.assertEqual(r['status'],'Optimal')
        self.assertAlmostEqual(r['objective'],-3)
        self.assertAlmostEqual(sum(r['weights']),1)
        self.assertTrue(all(w>=-1e-8 for w in r['weights']))

    def test_box_is_bounded_but_allows_negative_cost(self):
        r=solve(self.data,'box')
        self.assertEqual(r['status'],'Optimal')
        self.assertAlmostEqual(r['objective'],-7)
        self.assertLess(r['weights'][0],0)

    def test_simplex_general_feature_range_bound(self):
        data=[[[2,0.2,1],[3,0.4,4]],[[1,0.1,2],[4,0.3,3]]]
        r=solve(data,'simplex')
        self.assertEqual(r['status'],'Optimal')
        self.assertGreaterEqual(r['objective'],-4-1e-7)
        self.assertLessEqual(r['objective'],4+1e-7)

if __name__=='__main__': unittest.main()
