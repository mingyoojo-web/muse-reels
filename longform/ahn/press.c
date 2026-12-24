// The old press-photo look of the newsreel engine (tone, halation, dot screen, grain, scratches; only red survives), as plain C.
// gcc -O3 -march=native -ffast-math -fopenmp -shared -fPIC press.c -o press.so -lm
#include <math.h>
#include <stdint.h>
#include <stdlib.h>
#include <string.h>
#define NT 1024
static int W, H, bw, bh; static float *dot, *vig, *Y, *Rd, *Bl; static uint8_t *noise; static int *cx, *cy;
static float dA[4097], gA[4097], tR[4097], tG[4097], tB[4097];
static inline float cl(float x, float a, float b) { return x < a ? a : x > b ? b : x; }
static inline float ss(float a, float b, float x) { x = cl((x - a) / (b - a), 0, 1); return x * x * (3 - 2 * x); }
static inline float mx(float a, float b, float k) { return a + (b - a) * k; }
static float hs(float x, float y) { x = x * 123.34f; y = y * 456.21f; x -= floorf(x); y -= floorf(y); float d = x * (x + 45.32f) + y * (y + 45.32f); x += d; y += d; float v = x * y; return v - floorf(v); }
void init(int w, int h) {
  W = w; H = h; size_t n = (size_t)w * h; dot = malloc(4 * n); vig = malloc(4 * n); Y = malloc(4 * n); Rd = malloc(4 * n); noise = malloc(NT * NT); cx = malloc(4 * w); cy = malloc(4 * h);
  bw = (w + 15) / 16; bh = (h + 15) / 16; Bl = malloc(4 * (size_t)bw * bh); float k = 3.14159f / 3.1f * .7071f;
  for (int y = 0; y < h; y++) for (int x = 0; x < w; x++) { dot[y * w + x] = cosf((x + y) * k) * cosf((y - x) * k) * .5f; float a = (x + .5f) / w - .5f, b = ((y + .5f) / h - .47f) * .82f; vig[y * w + x] = 1 - .56f * ss(.30f, .78f, sqrtf(a * a + b * b)); }
  unsigned s = 12345; for (int i = 0; i < NT * NT; i++) { s = s * 1664525u + 1013904223u; noise[i] = s >> 24; }
  for (int x = 0; x < w; x++) cx[x] = (int)(x / 1.6f); for (int y = 0; y < h; y++) cy[y] = (int)(y / 1.6f);
  for (int i = 0; i <= 4096; i++) { float y = i / 4096.f; dA[i] = .17f * ss(.03f, .3f, y) * (1 - ss(.62f, 1.f, y)); gA[i] = .085f * (.45f + .55f * ss(0, .35f, y));
    float a = ss(0, .55f, y), b = ss(.45f, 1, y); tR[i] = mx(mx(.050f, .53f, a), .965f, b) * 255; tG[i] = mx(mx(.043f, .485f, a), .93f, b) * 255; tB[i] = mx(mx(.038f, .42f, a), .855f, b) * 255; }
}
// in: bgr; out: rgb; dx,dy: picture offset in px; fl: flash 0-1; dk: brightness; ct: contrast; wear: scratches and dust 0-1
void press(const uint8_t *in, uint8_t *out, float t, float dx, float dy, float fl, float dk, float ct, float wear) {
  int ix = (int)floorf(dx), iy = (int)floorf(dy); float fx = dx - ix, fy = dy - iy, w00 = (1 - fx) * (1 - fy), w10 = fx * (1 - fy), w01 = (1 - fx) * fy, w11 = fx * fy; float f = floorf(t * 15);
#pragma omp parallel for schedule(static)
  for (int y = 0; y < H; y++) { int y0 = y + iy, y1 = y0 + 1; y0 = y0 < 0 ? 0 : y0 >= H ? H - 1 : y0; y1 = y1 < 0 ? 0 : y1 >= H ? H - 1 : y1; const uint8_t *a = in + 3 * (size_t)W * y0, *b = in + 3 * (size_t)W * y1; float *q = Y + (size_t)W * y, *rd = Rd + (size_t)W * y;
    int x0 = ix < 0 ? -ix : 0, x1 = W - (ix > 0 ? ix : 0) - 1; if (x1 > W - 1) x1 = W - 1;
    for (int x = x0; x < x1; x++) { const uint8_t *p = a + 3 * (x + ix), *r = b + 3 * (x + ix); float B = (p[0] * w00 + p[3] * w10 + r[0] * w01 + r[3] * w11) * (1 / 255.f), G = (p[1] * w00 + p[4] * w10 + r[1] * w01 + r[4] * w11) * (1 / 255.f), R = (p[2] * w00 + p[5] * w10 + r[2] * w01 + r[5] * w11) * (1 / 255.f);
      float m = G > B ? G : B, z = cl((R - m - .10f) * 5.f, 0, 1); rd[x] = z * z * (3 - 2 * z); q[x] = R * .36f + G * .52f + B * .12f; }
    for (int x = 0; x < x0; x++) { q[x] = q[x0]; rd[x] = rd[x0]; } for (int x = x1; x < W; x++) { q[x] = q[x1 - 1]; rd[x] = rd[x1 - 1]; } }
  // wide soft copy of the light, 1/16 size, blurred
  float *A = malloc(4 * (size_t)bw * bh);
#pragma omp parallel for schedule(static)
  for (int j = 0; j < bh; j++) for (int i = 0; i < bw; i++) { float s = 0; int n = 0; for (int y = j * 16; y < (j + 1) * 16 && y < H; y += 2) for (int x = i * 16; x < (i + 1) * 16 && x < W; x += 2) { s += Y[(size_t)W * y + x]; n++; } A[j * bw + i] = s / n; }
  for (int j = 0; j < bh; j++) for (int i = 0; i < bw; i++) { float s = 0, ws = 0; for (int b = -2; b <= 2; b++) for (int a = -2; a <= 2; a++) { int p = i + a, q = j + b; if (p < 0 || q < 0 || p >= bw || q >= bh) continue; float w = 1.f / (1 + a * a + b * b); s += w * A[q * bw + p]; ws += w; } Bl[j * bw + i] = s / ws; }
  free(A); float kb = .30f * ss(.1f, .5f, ct), fk = 1 + (hs(f, 1) - .5f) * .035f; int ox = (int)(hs(f, 17) * NT), oy = (int)(hs(f, 31) * NT);
#pragma omp parallel for schedule(static)
  for (int y = 0; y < H; y++) { float *q = Y + (size_t)W * y, *rd = Rd + (size_t)W * y, *dt = dot + (size_t)W * y, *vg = vig + (size_t)W * y; const uint8_t *ns = noise + (size_t)NT * ((cy[y] + oy) & (NT - 1)); uint8_t *o = out + 3 * (size_t)W * y;
    float v = (y + .5f) / 16 - .5f; int j0 = (int)floorf(v); float fv = v - j0; int j1 = j0 + 1; j0 = j0 < 0 ? 0 : j0; j1 = j1 >= bh ? bh - 1 : j1; const float *b0 = Bl + j0 * bw, *b1 = Bl + j1 * bw;
    for (int x = 0; x < W; x++) { float u = (x + .5f) / 16 - .5f; int i0 = (int)(u + 1) - 1; float fu = u - i0; int i1 = i0 + 1; i0 = i0 < 0 ? 0 : i0; i1 = i1 >= bw ? bw - 1 : i1; float by = (b0[i0] * (1 - fu) + b0[i1] * fu) * (1 - fv) + (b1[i0] * (1 - fu) + b1[i1] * fu) * fv;
      float c = q[x]; c += kb * (by > .42f ? by - .42f : 0); c = cl(c, 0, 1); c = mx(c, c * c * (3 - 2 * c), ct) * fk; int k = (int)(cl(c, 0, 1) * 4096); c += dt[x] * dA[k]; k = (int)(cl(c, 0, 1) * 4096); c += (ns[(cx[x] + ox) & (NT - 1)] * (1 / 255.f) - .5f) * gA[k]; q[x] = c * vg[x]; } }
  if (wear > 0) { for (int i = 0; i < 2; i++) { float a = hs(floorf(t * 7) + i * 9, 5), x = hs(floorf(t * 3) + i * 4, 2) * W; if (a < .74f) continue; for (int y = 0; y < H; y++) { float xx = x + sinf(y * 9.f / H) * 2.5f; int k = (int)xx; if (k >= 0 && k < W) Y[(size_t)W * y + k] += .13f * wear * (.4f + .6f * hs(floorf(y * 24.f / H), f)); } }
    for (int i = 0; i < 4; i++) { if (hs(f, i + 60) < .66f) continue; float px = hs(f, i + 20) * W, py = hs(f, i + 40) * H, r = 1.2f + 3.2f * hs(px, py), s = hs(py, px) > .5f ? .45f : -.4f; for (int y = (int)(py - r - 1); y <= py + r + 1; y++) for (int x = (int)(px - r - 1); x <= px + r + 1; x++) if (x >= 0 && y >= 0 && x < W && y < H) { float d = hypotf(x - px, y - py); Y[(size_t)W * y + x] += wear * s * cl(r - d, 0, 1); } } }
#pragma omp parallel for schedule(static)
  for (int y = 0; y < H; y++) { float *q = Y + (size_t)W * y, *rd = Rd + (size_t)W * y; uint8_t *o = out + 3 * (size_t)W * y;
    for (int x = 0; x < W; x++) { float c = cl(q[x] * dk, 0, 1); c = mx(c, 1, fl); int k = (int)(c * 4096); float r = rd[x] * (1 - fl), e = (.22f + 1.6275f * c) * 255; o[3 * x] = (uint8_t)cl(mx(tR[k], .86f * e, r), 0, 255); o[3 * x + 1] = (uint8_t)cl(mx(tG[k], .13f * e, r), 0, 255); o[3 * x + 2] = (uint8_t)cl(mx(tB[k], .085f * e, r), 0, 255); } }
}
