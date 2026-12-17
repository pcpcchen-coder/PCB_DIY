// PCB_DIY T1 正位移（活塞式）點膠頭  v0.1
// 42 步進 + 行星減速 → 聯軸器 → T8×2 絲桿（608 軸承承受推力）→ 銅螺母滑台（MGN9C 線軌導引）
// → M6 推桿 + 列印推頭 → 美式點膠針筒的白色活塞
//
// 用法（OpenSCAD 2021.01 以上）：
//   openscad -o stl/frame.stl -D 'part="frame"' dispenser.scad
//   part 可選："assembly"（組裝預覽）、"frame"、"carriage"、"holder"、"tip"、"adapter"
//   holder / tip 依針筒大小：-D 'syringe="3cc"'（"3cc"、"5cc"、"10cc"）
//
// 座標：Z 向上；針筒軸心在 (0,0)；針筒凸緣的承座面在 z=0；+Y 是背板（朝 SV08 工具頭）。
// 標「量測」的尺寸是依常見規格先填的值，零件到貨後請用卡尺確認再列印。

part    = "assembly";
syringe = "3cc";
$fn = 64;

// ---------------- 針筒（美式點膠針筒）----------------
// [外徑, 內徑, 凸緣寬(X), 凸緣深(Y), 凸緣厚, 可用活塞行程]   全部「量測」
function syr(s) =
    s == "3cc"  ? [11.5,  9.6, 32.0, 19.5, 2.0, 50] :
    s == "5cc"  ? [14.5, 12.4, 32.2, 22.5, 2.0, 45] :
    s == "10cc" ? [18.6, 15.9, 34.0, 26.5, 2.2, 60] : undef;
S = syr(syringe);
OD = S[0]; ID = S[1]; FW = S[2]; FD = S[3]; FT = S[4];

// ---------------- 外購件 ----------------
gb_size     = 42.3;   // 減速機 / 馬達外框
gb_hole_sq  = 31;     // 減速機出力面螺絲孔距（量測；一般 NEMA17 也是 31）
gb_hole_d   = 3.4;    // M3（若減速機是 M4 改 4.5）
gb_boss_d   = 22;     // 出力面定位凸台直徑（量測）
brg_D = 22; brg_B = 7;          // 608ZZ
collar_h = 8;                   // 8 mm 軸環（固定環）厚度
coupler_L = 25;                 // 8×8 聯軸器長度（減速機出力軸若是 φ5，買 5×8）
nut_hole_d = 10.6; nut_pcd = 16; nut_flange_t = 3.5;   // T8 銅螺母（凸緣 φ22）
rail_len = 100; rail_w = 9; rail_h = 6.5; rail_pitch = 20; rail_end = 10;  // MGN9 線軌
blk_L = 28.9; blk_W = 20; blk_H = 10; blk_hx = 15; blk_hz = 10;           // MGN9C 滑塊

// ---------------- 機構配置 ----------------
ys     = 18;              // 絲桿軸心的 Y 位置（離針筒軸心）
T      = 60;              // 滑台行程
arm_t  = 12;              // 滑台橫臂厚度
ledge_t = 5;  ceil_t = 4;
fl_slot = FT + 0.6;
z_ct   = fl_slot + ceil_t;        // 針筒座頂面
zc_min = z_ct + 3;                // 滑台橫臂底面最低位置
zc_max = zc_min + T;
p2_t = brg_B + 2;                 // 軸承板（上方 2 mm 擋緣）
p2_bot = zc_max + arm_t + nut_flange_t + collar_h + 1.5;
p2_top = p2_bot + p2_t;
win_h  = 36;                      // 聯軸器窗口
p1_bot = p2_top + win_h;  p1_t = 6;  p1_top = p1_bot + p1_t;   // 減速機出力面
bp_y = ys + gb_size/2 + 2.35;     // 背板前表面 Y
bp_t = 8;
W = gb_size;
rail_z0 = zc_min - 16;
bot_z  = min(-ledge_t, rail_z0) - 2;
z_se   = zc_min - 1;                         // 絲桿下端
screw_len = p2_top + collar_h + 12 - z_se;   // 絲桿總長（含插入聯軸器 12 mm）
rod_L  = zc_max - z_ct - 1;                  // 橫臂底面到推頭底面
tip_h  = 10; tip_hole = 8;
rod_len = rod_L - (tip_h - tip_hole) + arm_t + 8;   // M6 螺桿長度（上方留 8 mm 給螺帽）
blk_front = bp_y - blk_H;                    // 滑塊安裝面 Y
mount_z = [25, p2_bot - 10];                 // 背板背面 4 顆 M3 熱熔螺母的高度

echo(str("== 絲桿總長 ", screw_len, " mm；M6 推桿長 ", rod_len, " mm；",
         "推頭最低到凸緣下 ", T - z_ct - 1, " mm；整體框架高 ", p1_top - bot_z, " mm =="));
assert(T + blk_L <= rail_len - 4, "線軌太短");
assert(z_se >= z_ct + 1, "絲桿撞針筒座");

// ---------------- 工具 ----------------
module m3_insert(depth=6) cylinder(d=4.2, h=depth);   // M3 熱熔螺母孔
module slot2d(w, y0, y1) { translate([-w/2, y0]) square([w, y1 - y0]); }

// ---------------- 框架（一體列印：背板 + 軸承板 + 減速機板 + 側牆）----------------
module frame() {
    difference() {
        union() {
            // 背板
            translate([-W/2, bp_y, bot_z]) cube([W, bp_t, p1_top - bot_z]);
            // 軸承板 / 減速機板
            for (zz = [[p2_bot, p2_t], [p1_bot, p1_t]])
                translate([-W/2, ys - gb_size/2, zz[0]]) cube([W, bp_y - (ys - gb_size/2) + 0.01, zz[1]]);
            // 兩側牆（前方開口方便鎖聯軸器）
            for (sx = [-1, 1]) translate([sx > 0 ? W/2 - 4 : -W/2, 8, p2_bot]) cube([4, bp_y - 8 + 0.01, p1_top - p2_bot]);
            // 軸承板下方三角肋
            for (sx = [-1, 1]) translate([sx > 0 ? W/2 - 4 : -W/2, 0, 0])
                hull() {
                    translate([0, bp_y - 0.01, p2_bot - 30]) cube([4, 0.01, 30]);
                    translate([0, 22, p2_bot - 0.01]) cube([4, bp_y - 22, 0.01]);
                }
        }
        // 608 軸承：從下方裝入，上方 2 mm 擋緣（孔 17.5 讓軸環穿過、壓住外環）
        translate([0, ys, p2_bot - 1]) cylinder(d=brg_D + 0.25, h=brg_B + 1);
        translate([0, ys, p2_bot]) cylinder(d=17.5, h=p2_t + 1);
        // 軸承下方擋片螺絲（M3 熱熔螺母 + 墊片壓住外環）
        for (sx = [-1, 1]) translate([sx * 13.5, ys, p2_bot - 0.01]) m3_insert(6);
        // 減速機出力面
        translate([0, ys, p1_bot - 1]) cylinder(d=gb_boss_d + 0.6, h=p1_t + 2);
        for (dx = [-1, 1], dy = [-1, 1])
            translate([dx * gb_hole_sq/2, ys + dy * gb_hole_sq/2, p1_bot - 1]) cylinder(d=gb_hole_d, h=p1_t + 2);
        // 線軌螺絲（前面裝 M3 熱熔螺母）
        for (i = [0 : rail_len/rail_pitch - 1])
            translate([0, bp_y - 0.01, rail_z0 + rail_end + i * rail_pitch]) rotate([-90, 0, 0]) m3_insert(6);
        // 針筒座固定螺絲：從背面鎖入（沉頭）
        for (sx = [-1, 1]) translate([sx * 17, bp_y - 1, (z_ct - ledge_t)/2]) rotate([-90, 0, 0]) {
            cylinder(d=3.4, h=bp_t + 2);
            translate([0, 0, bp_t + 1 - 1.8]) cylinder(d1=3.4, d2=6.8, h=1.81);
        }
        // 背面：接 SV08 轉接板的 4 顆 M3 熱熔螺母
        for (sx = [-1, 1], zz = mount_z) translate([sx * 15, bp_y + bp_t + 0.01, zz]) rotate([90, 0, 0]) m3_insert(6);
        // 線軌底下減重/走線槽
        translate([-W/2 - 1, bp_y + 3, p2_bot + 3]) cube([W + 2, 2.5, 6]);
    }
}

// ---------------- 滑台（銅螺母 + 推桿）----------------
// 本地座標：z=0 是橫臂底面（實際位置 zc_min..zc_max）
module carriage() {
    bz0 = arm_t/2 - blk_L/2;
    difference() {
        union() {
            // 鎖在 MGN9C 滑塊上的立板
            translate([-12, blk_front - 5, bz0]) cube([24, 5, blk_L]);
            // 橫臂
            hull() {
                translate([0, ys, 0]) cylinder(r=13, h=arm_t);
                translate([0, 0, 0]) cylinder(r=7.5, h=arm_t);
                translate([-12, blk_front - 5, 0]) cube([24, 5, arm_t]);
            }
        }
        // 滑塊 4 顆 M3（MGN9C 孔距 15 × 10）
        for (sx = [-1, 1], sz = [-1, 1])
            translate([sx * blk_hx/2, blk_front + 0.01, arm_t/2 + sz * blk_hz/2]) rotate([90, 0, 0]) {
                cylinder(d=3.4, h=6);
                translate([0, 0, 2.5]) cylinder(d=6, h=10);     // 螺絲頭沉孔
            }
        // 絲桿螺母
        translate([0, ys, -1]) cylinder(d=nut_hole_d, h=arm_t + 2);
        for (a = [45 : 90 : 315]) translate([nut_pcd/2 * cos(a), ys + nut_pcd/2 * sin(a), -1]) {
            cylinder(d=3.3, h=arm_t + 2);
            cylinder(d=6.6, h=4, $fn=6);                        // 底部 M3 螺帽槽
        }
        // M6 推桿
        translate([0, 0, -1]) cylinder(d=6.4, h=arm_t + 2);
    }
}

// ---------------- 針筒座（依針筒大小各印一個）----------------
module holder() {
    yf = -(FD/2 + 5);
    tip_d = ID - 0.4;
    difference() {
        union() {
            translate([-W/2, yf, -ledge_t]) cube([W, FD/2 + 3 - yf, z_ct + ledge_t]);
            for (sx = [-1, 1]) translate([sx > 0 ? 12.5 : -W/2, yf, -ledge_t]) cube([W/2 - 12.5, bp_y - yf, z_ct + ledge_t]);
        }
        // 凸緣槽（前方開口）
        translate([0, 0, 0]) linear_extrude(fl_slot) slot2d(FW + 1, yf - 1, FD/2 + 0.5);
        // 針筒本體槽
        translate([0, 0, -ledge_t - 1]) linear_extrude(ledge_t + 1.01) { slot2d(OD + 0.6, yf - 1, 0); circle(d=OD + 0.6); }
        // 頂板：推頭通道
        translate([0, 0, fl_slot - 0.01]) linear_extrude(ceil_t + 1) { slot2d(tip_d + 1.6, yf - 1, 0); circle(d=tip_d + 1.6); }
        // 前方插銷（M3×50 螺絲 + 蝶形螺帽）擋住凸緣
        translate([-W/2 - 1, -(FD/2 + 2), fl_slot/2]) rotate([0, 90, 0]) cylinder(d=3.4, h=W + 2);
        // 接背板：M3 熱熔螺母
        for (sx = [-1, 1]) translate([sx * 17, bp_y + 0.01, (z_ct - ledge_t)/2]) rotate([90, 0, 0]) m3_insert(7);
    }
}

// ---------------- 推頭（依針筒大小）：M6 螺桿直接旋入（自攻）----------------
module tip() {
    d = ID - 0.4;
    difference() {
        union() {
            cylinder(d=d, h=tip_h - 1);
            translate([0, 0, tip_h - 1]) cylinder(d1=d, d2=d - 2, h=1);
        }
        translate([0, 0, tip_h - tip_hole]) cylinder(d=5.0, h=tip_hole + 1);
    }
}

// ---------------- SV08 轉接板 ----------------
// 點膠頭背板用 2 條垂直長槽鎖上（可上下調整 ±10 mm，讓針尖低於噴嘴 3–5 mm）。
// th_holes：SV08 工具頭側面要用的螺絲孔位置（轉接板平面座標 [x, z]，原點在板子中心）。
// 這組數值是暫定值！到貨後量測工具頭側面現有的螺絲孔再填入（見 README §6）。
th_holes = [[-8, 12], [8, 12]];
th_hole_d = 3.4;
ad_h = mount_z[1] - mount_z[0] + 40;
module adapter() {
    difference() {
        translate([-W/2, 0, -ad_h/2]) cube([W, 6, ad_h]);
        // 點膠頭固定長槽
        for (sx = [-1, 1], zz = [-(mount_z[1] - mount_z[0])/2, (mount_z[1] - mount_z[0])/2])
            hull() for (dz = [-10, 10]) translate([sx * 15, -1, zz + dz]) rotate([-90, 0, 0]) cylinder(d=3.4, h=8);
        // 工具頭螺絲孔（沉頭在點膠頭這一面）
        for (h = th_holes) translate([h[0], -1, h[1]]) rotate([-90, 0, 0]) {
            cylinder(d=th_hole_d, h=8);
            cylinder(d1=th_hole_d * 2, d2=th_hole_d, h=th_hole_d/2 + 1);
        }
    }
}

// ---------------- 組裝預覽（含外購件示意）----------------
module ghost_parts(zc) {
    color("silver") translate([-rail_w/2, bp_y - rail_h, rail_z0]) cube([rail_w, rail_h, rail_len]);
    color("dimgray") translate([-blk_W/2, blk_front, zc + arm_t/2 - blk_L/2]) cube([blk_W, bp_y - rail_h - blk_front + 2, blk_L]);
    color("gold") translate([0, ys, z_se]) cylinder(d=8, h=screw_len);
    color("goldenrod") translate([0, ys, zc + arm_t]) cylinder(d=22, h=nut_flange_t);
    color("goldenrod") translate([0, ys, zc + arm_t - 11.5]) cylinder(d=10.2, h=11.5);
    color("lightgray") translate([0, ys, p2_bot - collar_h]) cylinder(d=16, h=collar_h);
    color("lightgray") translate([0, ys, p2_top - 2]) cylinder(d=16, h=collar_h);
    color("steelblue") translate([0, ys, p2_top + collar_h - 1]) cylinder(d=19, h=coupler_L);
    color("darkslategray") translate([-gb_size/2, ys - gb_size/2, p1_top]) cube([gb_size, gb_size, 35]);   // 減速機
    color("black") translate([-gb_size/2, ys - gb_size/2, p1_top + 35]) cube([gb_size, gb_size, 40]);      // 馬達
    color("gray") translate([0, 0, zc - rod_L + tip_h - tip_hole]) cylinder(d=6, h=rod_len);
    color("white", 0.5) translate([0, 0, 0]) { translate([0, 0, -74 + FT]) cylinder(d=OD, h=74 - FT); 
        translate([0, 0, 0]) linear_extrude(FT) square([FW, FD], center=true); }
    color("silver") translate([0, 0, -74 - 13]) cylinder(d=0.6, h=14);
}

module assembly() {
    zc = zc_min + T * 0.35;
    color("orange") frame();
    color("deepskyblue") translate([0, 0, zc]) carriage();
    color("limegreen") holder();
    color("tomato") translate([0, 0, zc - rod_L]) tip();
    color("violet", 0.8) translate([0, bp_y + bp_t, (mount_z[0] + mount_z[1])/2]) adapter();
    ghost_parts(zc);
}

if      (part == "assembly") assembly();
else if (part == "frame")    rotate([-90, 0, 0]) translate([0, -bp_y - bp_t, 0]) frame();   // 背面朝下列印
else if (part == "carriage") carriage();
else if (part == "holder")   holder();
else if (part == "tip")      rotate([180, 0, 0]) translate([0, 0, -tip_h]) tip();        // 平面朝下
else if (part == "adapter")  rotate([-90, 0, 0]) adapter();
