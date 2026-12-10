#include <algorithm>
#include <array>
#include <cassert>
#include <chrono>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <numeric>
#include <queue>
#include <sstream>
#include <string>
#include <tuple>
#include <unordered_map>
#include <vector>

using namespace std;

// Directions: 0=U, 1=D, 2=L, 3=R
constexpr int DR[4] = {-1, 1, 0, 0};
constexpr int DC[4] = {0, 0, -1, 1};
constexpr char DCH[4] = {'U', 'D', 'L', 'R'};

struct Maze {
    int V = 0;
    int start = -1;
    int goal = -1;
    bool is_tree = true;
    vector<array<int, 4>> nxt;
    vector<array<vector<int>, 4>> prev_list;
    vector<int> dist;
    vector<array<int, 4>> dir_need; // lower bound on U,D,L,R moves on tree path to goal
};

struct Region {
    vector<Maze> mazes;
};

vector<Region> parse_regions(const string& content) {
    vector<Region> regions;
    vector<string> grid;
    stringstream ss(content);
    string line;

    auto flush = [&]() {
        if (grid.empty()) return;
        int H = static_cast<int>(grid.size());
        int W = static_cast<int>(grid[0].size());
        vector<vector<int>> vis(H, vector<int>(W, 0));
        Region reg;

        for (int r = 0; r < H; ++r) {
            for (int c = 0; c < W; ++c) {
                if (grid[r][c] == '#' || vis[r][c]) continue;
                vector<pair<int, int>> nodes;
                queue<pair<int, int>> q;
                q.push({r, c});
                vis[r][c] = 1;
                int edge_doubled = 0;

                while (!q.empty()) {
                    auto [cr, cc] = q.front();
                    q.pop();
                    nodes.push_back({cr, cc});
                    for (int d = 0; d < 4; ++d) {
                        int nr = cr + DR[d], nc = cc + DC[d];
                        if (nr >= 0 && nr < H && nc >= 0 && nc < W && grid[nr][nc] != '#') {
                            edge_doubled++;
                            if (!vis[nr][nc]) {
                                vis[nr][nc] = 1;
                                q.push({nr, nc});
                            }
                        }
                    }
                }

                unordered_map<int, int> id_of;
                int V = static_cast<int>(nodes.size());
                Maze m;
                m.V = V;
                m.is_tree = (edge_doubled / 2 == V - 1);
                for (int i = 0; i < V; ++i) {
                    auto [cr, cc] = nodes[i];
                    id_of[cr * W + cc] = i;
                    if (grid[cr][cc] == '@') m.start = i;
                    if (grid[cr][cc] == 'S') m.goal = i;
                }
                assert(m.start >= 0 && m.goal >= 0);

                m.nxt.assign(V, {0, 0, 0, 0});
                m.prev_list.resize(V);
                for (int i = 0; i < V; ++i) {
                    auto [cr, cc] = nodes[i];
                    for (int d = 0; d < 4; ++d) {
                        int nr = cr + DR[d], nc = cc + DC[d];
                        auto it = id_of.find(nr * W + nc);
                        int to = (it != id_of.end()) ? it->second : i;
                        m.nxt[i][d] = to;
                        m.prev_list[to][d].push_back(i);
                    }
                }

                // BFS from goal for shortest distance and (for trees) mandatory direction counts
                m.dist.assign(V, -1);
                m.dir_need.assign(V, {0, 0, 0, 0});
                queue<int> bq;
                m.dist[m.goal] = 0;
                bq.push(m.goal);
                while (!bq.empty()) {
                    int u = bq.front();
                    bq.pop();
                    auto [ur, uc] = nodes[u];
                    for (int d = 0; d < 4; ++d) {
                        int nr = ur + DR[d], nc = uc + DC[d];
                        auto it = id_of.find(nr * W + nc);
                        if (it != id_of.end()) {
                            int v = it->second;
                            if (m.dist[v] == -1) {
                                m.dist[v] = m.dist[u] + 1;
                                if (m.is_tree) {
                                    m.dir_need[v] = m.dir_need[u];
                                    m.dir_need[v][d ^ 1]++;
                                }
                                bq.push(v);
                            }
                        }
                    }
                }
                reg.mazes.push_back(std::move(m));
            }
        }
        regions.push_back(std::move(reg));
        grid.clear();
    };

    while (getline(ss, line)) {
        if (!line.empty() && line.back() == '\r') line.pop_back();
        if (line.empty()) flush();
        else grid.push_back(line);
    }
    flush();
    return regions;
}

// Exact backward-BFS Pattern Database (PDB) over a subset of robots
struct PDB {
    vector<int> idx;
    vector<int> rad;
    int total_states = 1;
    vector<uint16_t> dist;

    void build(const Region& reg, const vector<int>& subset) {
        idx = subset;
        int m = static_cast<int>(idx.size());
        rad.resize(m);
        total_states = 1;
        for (int i = 0; i < m; ++i) {
            rad[i] = total_states;
            total_states *= reg.mazes[idx[i]].V;
        }
        dist.assign(total_states, 65535);

        int goal_code = 0;
        for (int i = 0; i < m; ++i) goal_code += reg.mazes[idx[i]].goal * rad[i];

        vector<int> q;
        q.reserve(total_states);
        dist[goal_code] = 0;
        q.push_back(goal_code);

        vector<const Maze*> mz(m);
        for (int i = 0; i < m; ++i) mz[i] = &reg.mazes[idx[i]];

        int pos[16];
        auto rec = [&](auto& self, int k, int d, int cur_code, uint16_t nd) -> void {
            if (k == m) {
                if (dist[cur_code] == 65535) {
                    dist[cur_code] = nd;
                    q.push_back(cur_code);
                }
                return;
            }
            const auto& pl = mz[k]->prev_list[pos[k]][d];
            int mult = rad[k];
            for (int p : pl) self(self, k + 1, d, cur_code + p * mult, nd);
        };

        size_t head = 0;
        while (head < q.size()) {
            int u = q[head++];
            uint16_t nd = dist[u] + 1;
            int tmp = u;
            for (int i = 0; i < m; ++i) {
                int V = mz[i]->V;
                pos[i] = tmp % V;
                tmp /= V;
            }
            for (int d = 0; d < 4; ++d) {
                bool ok = true;
                for (int i = 0; i < m; ++i) {
                    if (mz[i]->prev_list[pos[i]][d].empty()) {
                        ok = false;
                        break;
                    }
                }
                if (!ok) continue;
                rec(rec, 0, d, 0, nd);
            }
        }
    }

    inline uint16_t lookup(const int* state) const {
        int code = 0;
        for (size_t i = 0; i < idx.size(); ++i) code += state[idx[i]] * rad[i];
        return dist[code];
    }
};

// Verify that an instruction sequence brings all robots in `reg` to their shelters simultaneously
bool verify_sequence(const Region& reg, const string& seq) {
    int k = static_cast<int>(reg.mazes.size());
    vector<int> pos(k);
    for (int i = 0; i < k; ++i) pos[i] = reg.mazes[i].start;
    for (char ch : seq) {
        int d = (ch == 'U') ? 0 : (ch == 'D') ? 1 : (ch == 'L') ? 2 : 3;
        for (int i = 0; i < k; ++i) pos[i] = reg.mazes[i].nxt[pos[i]][d];
    }
    for (int i = 0; i < k; ++i) {
        if (pos[i] != reg.mazes[i].goal) return false;
    }
    return true;
}

// Reconstruct exact shortest path from a full-state PDB
string reconstruct_from_full_pdb(const Region& reg, const PDB& pdb) {
    int k = static_cast<int>(reg.mazes.size());
    int st[16], nst[16];
    for (int i = 0; i < k; ++i) st[i] = reg.mazes[i].start;
    int rem = pdb.lookup(st);
    string seq;
    seq.reserve(rem);
    while (rem > 0) {
        bool moved = false;
        for (int d = 0; d < 4; ++d) {
            for (int i = 0; i < k; ++i) nst[i] = reg.mazes[i].nxt[st[i]][d];
            if (pdb.lookup(nst) == rem - 1) {
                seq.push_back(DCH[d]);
                for (int i = 0; i < k; ++i) st[i] = nst[i];
                rem--;
                moved = true;
                break;
            }
        }
        assert(moved);
    }
    return seq;
}

// Dial's-bucket A* with admissible + consistent PDBs and tree direction-count lower bound
pair<int, string> solve_astar_pdbs(const Region& reg, const vector<PDB>& pdbs) {
    int k = static_cast<int>(reg.mazes.size());
    int maxV = 0;
    bool all_trees = true;
    for (const auto& m : reg.mazes) {
        maxV = max(maxV, m.V);
        if (!m.is_tree) all_trees = false;
    }
    int bits = 0;
    while ((1 << bits) < maxV) bits++;
    assert(k * bits <= 64);
    uint64_t mask = (1ULL << bits) - 1;

    auto pack = [&](const int* st) -> uint64_t {
        uint64_t res = 0;
        for (int i = k - 1; i >= 0; --i) res = (res << bits) | static_cast<uint64_t>(st[i]);
        return res;
    };
    auto unpack = [&](uint64_t code, int* st) {
        for (int i = 0; i < k; ++i) {
            st[i] = static_cast<int>(code & mask);
            code >>= bits;
        }
    };

    int start_st[16], goal_st[16];
    for (int i = 0; i < k; ++i) {
        start_st[i] = reg.mazes[i].start;
        goal_st[i] = reg.mazes[i].goal;
    }
    uint64_t start_code = pack(start_st);
    uint64_t goal_code = pack(goal_st);

    auto calc_h = [&](const int* st) -> int {
        int h = 0;
        if (all_trees) {
            int mu = 0, md = 0, ml = 0, mr = 0;
            for (int i = 0; i < k; ++i) {
                const auto& dn = reg.mazes[i].dir_need[st[i]];
                if (dn[0] > mu) mu = dn[0];
                if (dn[1] > md) md = dn[1];
                if (dn[2] > ml) ml = dn[2];
                if (dn[3] > mr) mr = dn[3];
            }
            h = mu + md + ml + mr;
        } else {
            for (int i = 0; i < k; ++i) h = max(h, reg.mazes[i].dist[st[i]]);
        }
        for (const auto& pdb : pdbs) {
            int v = pdb.lookup(st);
            if (v > h) h = v;
        }
        return h;
    };

    struct NodeInfo {
        uint16_t g;
        uint8_t dir;
        uint64_t parent;
    };

    unordered_map<uint64_t, NodeInfo> best;
    best.reserve(1 << 16);
    best[start_code] = {0, 255, start_code};

    int h0 = calc_h(start_st);
    vector<vector<uint64_t>> buckets(h0 + 128);
    buckets[h0].push_back(start_code);

    int cur_f = h0;
    size_t expanded = 0;
    int st[16], nst[16];

    while (cur_f < static_cast<int>(buckets.size())) {
        while (cur_f < static_cast<int>(buckets.size()) && buckets[cur_f].empty()) cur_f++;
        if (cur_f >= static_cast<int>(buckets.size())) break;

        uint64_t u = buckets[cur_f].back();
        buckets[cur_f].pop_back();
        const auto info = best[u];

        if (u == goal_code) {
            if (info.g > cur_f) continue;
            string seq;
            seq.reserve(info.g);
            uint64_t cur = goal_code;
            while (cur != start_code) {
                auto it = best.find(cur);
                seq.push_back(DCH[it->second.dir]);
                cur = it->second.parent;
            }
            reverse(seq.begin(), seq.end());
            cerr << "  [A*] h0=" << h0 << " opt=" << info.g
                 << " expanded=" << expanded << " visited=" << best.size() << "\n";
            return {static_cast<int>(info.g), seq};
        }

        unpack(u, st);
        int hu = calc_h(st);
        if (info.g + hu > cur_f) continue;

        expanded++;
        for (int d = 0; d < 4; ++d) {
            bool changed = false;
            for (int i = 0; i < k; ++i) {
                nst[i] = reg.mazes[i].nxt[st[i]][d];
                if (nst[i] != st[i]) changed = true;
            }
            if (!changed) continue;
            uint64_t v = pack(nst);
            uint16_t ng = info.g + 1;
            auto it = best.find(v);
            if (it == best.end() || ng < it->second.g) {
                int hv = calc_h(nst);
                if (hv >= 65535) continue;
                best[v] = {ng, static_cast<uint8_t>(d), u};
                int nf = ng + hv;
                if (nf >= static_cast<int>(buckets.size())) buckets.resize(nf + 64);
                buckets[nf].push_back(v);
            }
        }
    }
    return {-1, ""};
}

pair<int, string> solve_region_p2(const Region& reg) {
    int k = static_cast<int>(reg.mazes.size());
    long long prod = 1;
    for (const auto& m : reg.mazes) {
        if (prod < 1000000000LL) prod *= m.V;
    }

    // Small state space: direct exact backward BFS
    if (prod <= 3000000LL) {
        vector<int> all(k);
        iota(all.begin(), all.end(), 0);
        PDB full;
        full.build(reg, all);
        string seq = reconstruct_from_full_pdb(reg, full);
        return {static_cast<int>(seq.size()), seq};
    }

    // Large state space: build compact admissible PDBs and run bucket A*
    int start_st[16];
    for (int i = 0; i < k; ++i) start_st[i] = reg.mazes[i].start;

    vector<PDB> pdbs;
    vector<tuple<int, int, int>> pairs_ranked;
    for (int a = 0; a < k; ++a) {
        for (int b = a + 1; b < k; ++b) {
            if (static_cast<long long>(reg.mazes[a].V) * reg.mazes[b].V <= 200000LL) {
                PDB p;
                p.build(reg, {a, b});
                pairs_ranked.push_back({p.lookup(start_st), a, b});
                pdbs.push_back(std::move(p));
            }
        }
    }
    sort(pairs_ranked.rbegin(), pairs_ranked.rend());

    // Build higher-order PDBs dynamically up to a ~150k states/PDB budget
    const long long PDB_STATE_BUDGET = 150000LL;
    int max_sub_size = 2;
    long long test_prod = 1;
    for (int i = 0; i < k; ++i) {
        if (test_prod * reg.mazes[i].V <= PDB_STATE_BUDGET) {
            test_prod *= reg.mazes[i].V;
            max_sub_size = i + 1;
        } else {
            break;
        }
    }

    if (max_sub_size >= 3) {
        // Greedy-hard subsets seeded from top-ranked pairs + covering blocks
        vector<vector<int>> subsets;
        int num_seeds = min<int>(4, static_cast<int>(pairs_ranked.size()));
        for (int s = 0; s < num_seeds; ++s) {
            vector<int> gset = {get<1>(pairs_ranked[s]), get<2>(pairs_ranked[s])};
            while (static_cast<int>(gset.size()) < max_sub_size) {
                int best_r = -1, best_d = -1;
                for (int r = 0; r < k; ++r) {
                    if (find(gset.begin(), gset.end(), r) != gset.end()) continue;
                    vector<int> cand = gset;
                    cand.push_back(r);
                    PDB p;
                    p.build(reg, cand);
                    int d0 = p.lookup(start_st);
                    if (d0 > best_d) {
                        best_d = d0;
                        best_r = r;
                    }
                }
                if (best_r == -1) break;
                gset.push_back(best_r);
            }
            sort(gset.begin(), gset.end());
            if (find(subsets.begin(), subsets.end(), gset) == subsets.end()) {
                subsets.push_back(gset);
            }
        }
        // Ensure every robot appears in at least one higher-order PDB
        for (int start = 0; start < k; start += max_sub_size) {
            vector<int> blk;
            for (int j = 0; j < max_sub_size; ++j) blk.push_back((start + j) % k);
            sort(blk.begin(), blk.end());
            if (find(subsets.begin(), subsets.end(), blk) == subsets.end()) {
                subsets.push_back(blk);
            }
        }
        for (const auto& sub : subsets) {
            PDB p;
            p.build(reg, sub);
            pdbs.push_back(std::move(p));
        }
    }

    return solve_astar_pdbs(reg, pdbs);
}

int main(int argc, char** argv) {
    string filename = argc > 1 ? argv[1] : "input.txt";
    ifstream fin(filename);
    if (!fin) {
        cerr << "Error: could not open " << filename << "\n";
        return 1;
    }
    stringstream buf;
    buf << fin.rdbuf();

    auto t_start = chrono::steady_clock::now();
    auto regions = parse_regions(buf.str());

    long long prod_p1 = 1;
    long long prod_p2 = 1;
    for (size_t i = 0; i < regions.size(); ++i) {
        auto tr0 = chrono::steady_clock::now();
        long long s1 = 0;
        for (const auto& m : regions[i].mazes) s1 += m.dist[m.start];
        auto [s2, seq] = solve_region_p2(regions[i]);
        assert(verify_sequence(regions[i], seq));
        auto tr1 = chrono::steady_clock::now();
        double ms = chrono::duration<double, milli>(tr1 - tr0).count();

        prod_p1 *= s1;
        prod_p2 *= s2;
        cout << "Region " << (i + 1) << " (k=" << regions[i].mazes.size()
             << ", V=" << regions[i].mazes[0].V << "): P1=" << s1
             << ", P2=" << s2 << " [verified, " << ms << " ms]\n";
    }
    auto t_end = chrono::steady_clock::now();
    double total_ms = chrono::duration<double, milli>(t_end - t_start).count();

    cout << "Part 1: " << prod_p1 << "\n";
    cout << "Part 2: " << prod_p2 << "\n";
    cout << "Total time: " << total_ms << " ms\n";
    return 0;
}
