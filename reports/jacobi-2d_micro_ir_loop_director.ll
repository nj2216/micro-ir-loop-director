; ModuleID = '/home/jeevan/polybench/stencils/jacobi-2d/jacobi-2d.c'
source_filename = "/home/jeevan/polybench/stencils/jacobi-2d/jacobi-2d.c"
target datalayout = "e-m:e-p270:32:32-p271:32:32-p272:64:64-i64:64-f80:128-n8:16:32:64-S128"
target triple = "x86_64-conda-linux-gnu"

@stderr = external local_unnamed_addr global ptr, align 8
@.str.1 = private unnamed_addr constant [23 x i8] c"==BEGIN DUMP_ARRAYS==\0A\00", align 1
@.str.2 = private unnamed_addr constant [15 x i8] c"begin dump: %s\00", align 1
@.str.3 = private unnamed_addr constant [2 x i8] c"A\00", align 1
@.str.5 = private unnamed_addr constant [8 x i8] c"%0.2lf \00", align 1
@.str.6 = private unnamed_addr constant [17 x i8] c"\0Aend   dump: %s\0A\00", align 1
@.str.7 = private unnamed_addr constant [23 x i8] c"==END   DUMP_ARRAYS==\0A\00", align 1

; Function Attrs: nounwind uwtable
define dso_local i32 @main(i32 noundef %0, ptr nocapture noundef readonly %1) local_unnamed_addr #0 {
  %3 = tail call ptr @polybench_alloc_data(i64 noundef 1690000, i32 noundef 8) #7
  %4 = ptrtoint ptr %3 to i64
  %5 = tail call ptr @polybench_alloc_data(i64 noundef 1690000, i32 noundef 8) #7
  %6 = ptrtoint ptr %5 to i64
  br label %7

7:                                                ; preds = %50, %2
  %8 = phi i64 [ 0, %2 ], [ %51, %50 ]
  %9 = trunc i64 %8 to i32
  %10 = sitofp i32 %9 to double
  %11 = mul nuw nsw i64 %8, 10400
  %12 = add i64 %11, %4
  %13 = add i64 %11, %6
  %14 = sub i64 %13, %12
  %15 = icmp ult i64 %14, 16
  br i1 %15, label %35, label %16

16:                                               ; preds = %7
  %17 = insertelement <2 x double> poison, double %10, i64 0
  %18 = shufflevector <2 x double> %17, <2 x double> poison, <2 x i32> zeroinitializer
  br label %19

19:                                               ; preds = %19, %16
  %20 = phi i64 [ 0, %16 ], [ %32, %19 ]
  %21 = phi <2 x i32> [ <i32 0, i32 1>, %16 ], [ %33, %19 ]
  %22 = add <2 x i32> %21, <i32 2, i32 2>
  %23 = sitofp <2 x i32> %22 to <2 x double>
  %24 = tail call <2 x double> @llvm.fmuladd.v2f64(<2 x double> %18, <2 x double> %23, <2 x double> <double 2.000000e+00, double 2.000000e+00>)
  %25 = fdiv <2 x double> %24, <double 1.300000e+03, double 1.300000e+03>
  %26 = getelementptr inbounds [1300 x double], ptr %3, i64 %8, i64 %20
  store <2 x double> %25, ptr %26, align 8, !tbaa !5
  %27 = add <2 x i32> %21, <i32 3, i32 3>
  %28 = sitofp <2 x i32> %27 to <2 x double>
  %29 = tail call <2 x double> @llvm.fmuladd.v2f64(<2 x double> %18, <2 x double> %28, <2 x double> <double 3.000000e+00, double 3.000000e+00>)
  %30 = fdiv <2 x double> %29, <double 1.300000e+03, double 1.300000e+03>
  %31 = getelementptr inbounds [1300 x double], ptr %5, i64 %8, i64 %20
  store <2 x double> %30, ptr %31, align 8, !tbaa !5
  %32 = add nuw i64 %20, 2
  %33 = add <2 x i32> %21, <i32 2, i32 2>
  %34 = icmp eq i64 %32, 1300
  br i1 %34, label %50, label %19, !llvm.loop !9

35:                                               ; preds = %7, %35
  %36 = phi i64 [ %48, %35 ], [ 0, %7 ]
  %37 = trunc i64 %36 to i32
  %38 = add i32 %37, 2
  %39 = sitofp i32 %38 to double
  %40 = tail call double @llvm.fmuladd.f64(double %10, double %39, double 2.000000e+00)
  %41 = fdiv double %40, 1.300000e+03
  %42 = getelementptr inbounds [1300 x double], ptr %3, i64 %8, i64 %36
  store double %41, ptr %42, align 8, !tbaa !5
  %43 = add i32 %37, 3
  %44 = sitofp i32 %43 to double
  %45 = tail call double @llvm.fmuladd.f64(double %10, double %44, double 3.000000e+00)
  %46 = fdiv double %45, 1.300000e+03
  %47 = getelementptr inbounds [1300 x double], ptr %5, i64 %8, i64 %36
  store double %46, ptr %47, align 8, !tbaa !5
  %48 = add nuw nsw i64 %36, 1
  %49 = icmp eq i64 %48, 1300
  br i1 %49, label %50, label %35, !llvm.loop !13

50:                                               ; preds = %19, %35
  %51 = add nuw nsw i64 %8, 1
  %52 = icmp eq i64 %51, 1300
  br i1 %52, label %53, label %7, !llvm.loop !14

53:                                               ; preds = %50
  tail call void (...) @polybench_timer_start() #7
  %54 = getelementptr double, ptr %3, i64 -1
  %55 = getelementptr double, ptr %5, i64 -1
  %56 = getelementptr double, ptr %5, i64 -1
  %57 = getelementptr double, ptr %3, i64 -1
  br label %58

58:                                               ; preds = %252, %53
  %59 = phi i32 [ 0, %53 ], [ %253, %252 ]
  br label %60

60:                                               ; preds = %153, %58
  %61 = phi i64 [ %155, %153 ], [ 0, %58 ]
  %62 = phi i64 [ %63, %153 ], [ 1, %58 ]
  %63 = add nuw nsw i64 %62, 1
  %64 = add nsw i64 %62, -1
  %65 = mul nuw nsw i64 %61, 10400
  %66 = add i64 %65, 31192
  %67 = getelementptr i8, ptr %3, i64 %66
  %68 = or i64 %65, 8
  %69 = getelementptr i8, ptr %3, i64 %68
  %70 = add i64 %65, 20792
  %71 = getelementptr i8, ptr %5, i64 %70
  %72 = add i64 %65, 10408
  %73 = getelementptr i8, ptr %5, i64 %72
  %74 = icmp ult ptr %73, %67
  %75 = icmp ult ptr %69, %71
  %76 = and i1 %74, %75
  br i1 %76, label %115, label %77

77:                                               ; preds = %60, %77
  %78 = phi i64 [ %113, %77 ], [ 0, %60 ]
  %79 = shl i64 %78, 1
  %80 = or i64 %79, 1
  %81 = getelementptr [1300 x double], ptr %54, i64 %62, i64 %80
  %82 = load <4 x double>, ptr %81, align 8, !tbaa !5
  %83 = shufflevector <4 x double> %82, <4 x double> poison, <2 x i32> <i32 0, i32 2>
  %84 = shufflevector <4 x double> %82, <4 x double> poison, <2 x i32> <i32 1, i32 3>
  %85 = fadd <2 x double> %84, %83
  %86 = or i64 %79, 2
  %87 = getelementptr inbounds [1300 x double], ptr %3, i64 %62, i64 %86
  %88 = getelementptr inbounds double, ptr %87, i64 -1
  %89 = load <4 x double>, ptr %88, align 8, !tbaa !5
  %90 = shufflevector <4 x double> %89, <4 x double> poison, <2 x i32> <i32 1, i32 3>
  %91 = fadd <2 x double> %85, %90
  %92 = getelementptr inbounds [1300 x double], ptr %3, i64 %63, i64 %80
  %93 = load <4 x double>, ptr %92, align 8, !tbaa !5
  %94 = shufflevector <4 x double> %93, <4 x double> poison, <2 x i32> <i32 0, i32 2>
  %95 = shufflevector <4 x double> %93, <4 x double> poison, <2 x i32> <i32 1, i32 3>
  %96 = fadd <2 x double> %91, %94
  %97 = getelementptr inbounds [1300 x double], ptr %3, i64 %64, i64 %80
  %98 = load <4 x double>, ptr %97, align 8, !tbaa !5
  %99 = shufflevector <4 x double> %98, <4 x double> poison, <2 x i32> <i32 0, i32 2>
  %100 = shufflevector <4 x double> %98, <4 x double> poison, <2 x i32> <i32 1, i32 3>
  %101 = fadd <2 x double> %96, %99
  %102 = fmul <2 x double> %101, <double 2.000000e-01, double 2.000000e-01>
  %103 = load <4 x double>, ptr %87, align 8, !tbaa !5
  %104 = shufflevector <4 x double> %103, <4 x double> poison, <2 x i32> <i32 1, i32 3>
  %105 = fadd <4 x double> %103, %89
  %106 = shufflevector <4 x double> %105, <4 x double> poison, <2 x i32> <i32 0, i32 2>
  %107 = fadd <2 x double> %106, %104
  %108 = fadd <2 x double> %107, %95
  %109 = fadd <2 x double> %108, %100
  %110 = fmul <2 x double> %109, <double 2.000000e-01, double 2.000000e-01>
  %111 = getelementptr [1300 x double], ptr %55, i64 %62, i64 %86
  %112 = shufflevector <2 x double> %102, <2 x double> %110, <4 x i32> <i32 0, i32 2, i32 1, i32 3>
  store <4 x double> %112, ptr %111, align 8, !tbaa !5
  %113 = add nuw i64 %78, 2
  %114 = icmp eq i64 %113, 648
  br i1 %114, label %115, label %77, !llvm.loop !15

115:                                              ; preds = %77, %60
  %116 = phi i64 [ 1, %60 ], [ 1297, %77 ]
  br label %117

117:                                              ; preds = %115, %117
  %118 = phi i64 [ %140, %117 ], [ %116, %115 ]
  %119 = getelementptr inbounds [1300 x double], ptr %3, i64 %62, i64 %118
  %120 = load double, ptr %119, align 8, !tbaa !5
  %121 = add nsw i64 %118, -1
  %122 = getelementptr inbounds [1300 x double], ptr %3, i64 %62, i64 %121
  %123 = load double, ptr %122, align 8, !tbaa !5
  %124 = fadd double %120, %123
  %125 = add nuw nsw i64 %118, 1
  %126 = getelementptr inbounds [1300 x double], ptr %3, i64 %62, i64 %125
  %127 = load double, ptr %126, align 8, !tbaa !5
  %128 = fadd double %124, %127
  %129 = getelementptr inbounds [1300 x double], ptr %3, i64 %63, i64 %118
  %130 = load double, ptr %129, align 8, !tbaa !5
  %131 = fadd double %128, %130
  %132 = getelementptr inbounds [1300 x double], ptr %3, i64 %64, i64 %118
  %133 = load double, ptr %132, align 8, !tbaa !5
  %134 = fadd double %131, %133
  %135 = fmul double %134, 2.000000e-01
  %136 = getelementptr inbounds [1300 x double], ptr %5, i64 %62, i64 %118
  store double %135, ptr %136, align 8, !tbaa !5
  %137 = load double, ptr %126, align 8, !tbaa !5
  %138 = load double, ptr %119, align 8, !tbaa !5
  %139 = fadd double %137, %138
  %140 = add nuw nsw i64 %118, 2
  %141 = getelementptr inbounds [1300 x double], ptr %3, i64 %62, i64 %140
  %142 = load double, ptr %141, align 8, !tbaa !5
  %143 = fadd double %139, %142
  %144 = getelementptr inbounds [1300 x double], ptr %3, i64 %63, i64 %125
  %145 = load double, ptr %144, align 8, !tbaa !5
  %146 = fadd double %143, %145
  %147 = getelementptr inbounds [1300 x double], ptr %3, i64 %64, i64 %125
  %148 = load double, ptr %147, align 8, !tbaa !5
  %149 = fadd double %146, %148
  %150 = fmul double %149, 2.000000e-01
  %151 = getelementptr inbounds [1300 x double], ptr %5, i64 %62, i64 %125
  store double %150, ptr %151, align 8, !tbaa !5
  %152 = icmp ult i64 %118, 1297
  br i1 %152, label %117, label %153, !llvm.loop !16

153:                                              ; preds = %117
  %154 = icmp eq i64 %63, 1299
  %155 = add i64 %61, 1
  br i1 %154, label %156, label %60, !llvm.loop !17

156:                                              ; preds = %153, %249
  %157 = phi i64 [ %251, %249 ], [ 0, %153 ]
  %158 = phi i64 [ %159, %249 ], [ 1, %153 ]
  %159 = add nuw nsw i64 %158, 1
  %160 = add nsw i64 %158, -1
  %161 = mul nuw nsw i64 %157, 10400
  %162 = add i64 %161, 31192
  %163 = getelementptr i8, ptr %5, i64 %162
  %164 = or i64 %161, 8
  %165 = getelementptr i8, ptr %5, i64 %164
  %166 = add i64 %161, 20792
  %167 = getelementptr i8, ptr %3, i64 %166
  %168 = add i64 %161, 10408
  %169 = getelementptr i8, ptr %3, i64 %168
  %170 = icmp ult ptr %169, %163
  %171 = icmp ult ptr %165, %167
  %172 = and i1 %170, %171
  br i1 %172, label %211, label %173

173:                                              ; preds = %156, %173
  %174 = phi i64 [ %209, %173 ], [ 0, %156 ]
  %175 = shl i64 %174, 1
  %176 = or i64 %175, 1
  %177 = getelementptr [1300 x double], ptr %56, i64 %158, i64 %176
  %178 = load <4 x double>, ptr %177, align 8, !tbaa !5
  %179 = shufflevector <4 x double> %178, <4 x double> poison, <2 x i32> <i32 0, i32 2>
  %180 = shufflevector <4 x double> %178, <4 x double> poison, <2 x i32> <i32 1, i32 3>
  %181 = fadd <2 x double> %180, %179
  %182 = or i64 %175, 2
  %183 = getelementptr inbounds [1300 x double], ptr %5, i64 %158, i64 %182
  %184 = getelementptr inbounds double, ptr %183, i64 -1
  %185 = load <4 x double>, ptr %184, align 8, !tbaa !5
  %186 = shufflevector <4 x double> %185, <4 x double> poison, <2 x i32> <i32 1, i32 3>
  %187 = fadd <2 x double> %181, %186
  %188 = getelementptr inbounds [1300 x double], ptr %5, i64 %159, i64 %176
  %189 = load <4 x double>, ptr %188, align 8, !tbaa !5
  %190 = shufflevector <4 x double> %189, <4 x double> poison, <2 x i32> <i32 0, i32 2>
  %191 = shufflevector <4 x double> %189, <4 x double> poison, <2 x i32> <i32 1, i32 3>
  %192 = fadd <2 x double> %187, %190
  %193 = getelementptr inbounds [1300 x double], ptr %5, i64 %160, i64 %176
  %194 = load <4 x double>, ptr %193, align 8, !tbaa !5
  %195 = shufflevector <4 x double> %194, <4 x double> poison, <2 x i32> <i32 0, i32 2>
  %196 = shufflevector <4 x double> %194, <4 x double> poison, <2 x i32> <i32 1, i32 3>
  %197 = fadd <2 x double> %192, %195
  %198 = fmul <2 x double> %197, <double 2.000000e-01, double 2.000000e-01>
  %199 = load <4 x double>, ptr %183, align 8, !tbaa !5
  %200 = shufflevector <4 x double> %199, <4 x double> poison, <2 x i32> <i32 1, i32 3>
  %201 = fadd <4 x double> %199, %185
  %202 = shufflevector <4 x double> %201, <4 x double> poison, <2 x i32> <i32 0, i32 2>
  %203 = fadd <2 x double> %202, %200
  %204 = fadd <2 x double> %203, %191
  %205 = fadd <2 x double> %204, %196
  %206 = fmul <2 x double> %205, <double 2.000000e-01, double 2.000000e-01>
  %207 = getelementptr [1300 x double], ptr %57, i64 %158, i64 %182
  %208 = shufflevector <2 x double> %198, <2 x double> %206, <4 x i32> <i32 0, i32 2, i32 1, i32 3>
  store <4 x double> %208, ptr %207, align 8, !tbaa !5
  %209 = add nuw i64 %174, 2
  %210 = icmp eq i64 %209, 648
  br i1 %210, label %211, label %173, !llvm.loop !18

211:                                              ; preds = %173, %156
  %212 = phi i64 [ 1, %156 ], [ 1297, %173 ]
  br label %213

213:                                              ; preds = %211, %213
  %214 = phi i64 [ %236, %213 ], [ %212, %211 ]
  %215 = getelementptr inbounds [1300 x double], ptr %5, i64 %158, i64 %214
  %216 = load double, ptr %215, align 8, !tbaa !5
  %217 = add nsw i64 %214, -1
  %218 = getelementptr inbounds [1300 x double], ptr %5, i64 %158, i64 %217
  %219 = load double, ptr %218, align 8, !tbaa !5
  %220 = fadd double %216, %219
  %221 = add nuw nsw i64 %214, 1
  %222 = getelementptr inbounds [1300 x double], ptr %5, i64 %158, i64 %221
  %223 = load double, ptr %222, align 8, !tbaa !5
  %224 = fadd double %220, %223
  %225 = getelementptr inbounds [1300 x double], ptr %5, i64 %159, i64 %214
  %226 = load double, ptr %225, align 8, !tbaa !5
  %227 = fadd double %224, %226
  %228 = getelementptr inbounds [1300 x double], ptr %5, i64 %160, i64 %214
  %229 = load double, ptr %228, align 8, !tbaa !5
  %230 = fadd double %227, %229
  %231 = fmul double %230, 2.000000e-01
  %232 = getelementptr inbounds [1300 x double], ptr %3, i64 %158, i64 %214
  store double %231, ptr %232, align 8, !tbaa !5
  %233 = load double, ptr %222, align 8, !tbaa !5
  %234 = load double, ptr %215, align 8, !tbaa !5
  %235 = fadd double %233, %234
  %236 = add nuw nsw i64 %214, 2
  %237 = getelementptr inbounds [1300 x double], ptr %5, i64 %158, i64 %236
  %238 = load double, ptr %237, align 8, !tbaa !5
  %239 = fadd double %235, %238
  %240 = getelementptr inbounds [1300 x double], ptr %5, i64 %159, i64 %221
  %241 = load double, ptr %240, align 8, !tbaa !5
  %242 = fadd double %239, %241
  %243 = getelementptr inbounds [1300 x double], ptr %5, i64 %160, i64 %221
  %244 = load double, ptr %243, align 8, !tbaa !5
  %245 = fadd double %242, %244
  %246 = fmul double %245, 2.000000e-01
  %247 = getelementptr inbounds [1300 x double], ptr %3, i64 %158, i64 %221
  store double %246, ptr %247, align 8, !tbaa !5
  %248 = icmp ult i64 %214, 1297
  br i1 %248, label %213, label %249, !llvm.loop !19

249:                                              ; preds = %213
  %250 = icmp eq i64 %159, 1299
  %251 = add i64 %157, 1
  br i1 %250, label %252, label %156, !llvm.loop !20

252:                                              ; preds = %249
  %253 = add nuw nsw i32 %59, 1
  %254 = icmp eq i32 %253, 500
  br i1 %254, label %255, label %58, !llvm.loop !21

255:                                              ; preds = %252
  tail call void (...) @polybench_timer_stop() #7
  tail call void (...) @polybench_timer_print() #7
  %256 = icmp sgt i32 %0, 42
  br i1 %256, label %257, label %293

257:                                              ; preds = %255
  %258 = load ptr, ptr %1, align 8, !tbaa !22
  %259 = load i8, ptr %258, align 1
  %260 = icmp eq i8 %259, 0
  br i1 %260, label %261, label %293

261:                                              ; preds = %257
  %262 = load ptr, ptr @stderr, align 8, !tbaa !22
  %263 = tail call i64 @fwrite(ptr nonnull @.str.1, i64 22, i64 1, ptr %262) #8
  %264 = load ptr, ptr @stderr, align 8, !tbaa !22
  %265 = tail call i32 (ptr, ptr, ...) @fprintf(ptr noundef %264, ptr noundef nonnull @.str.2, ptr noundef nonnull @.str.3) #8
  br label %266

266:                                              ; preds = %285, %261
  %267 = phi i64 [ 0, %261 ], [ %286, %285 ]
  %268 = mul nuw nsw i64 %267, 1300
  br label %269

269:                                              ; preds = %278, %266
  %270 = phi i64 [ 0, %266 ], [ %283, %278 ]
  %271 = add nuw nsw i64 %270, %268
  %272 = trunc i64 %271 to i32
  %273 = urem i32 %272, 20
  %274 = icmp eq i32 %273, 0
  br i1 %274, label %275, label %278

275:                                              ; preds = %269
  %276 = load ptr, ptr @stderr, align 8, !tbaa !22
  %277 = tail call i32 @fputc(i32 10, ptr %276)
  br label %278

278:                                              ; preds = %275, %269
  %279 = load ptr, ptr @stderr, align 8, !tbaa !22
  %280 = getelementptr inbounds [1300 x double], ptr %3, i64 %267, i64 %270
  %281 = load double, ptr %280, align 8, !tbaa !5
  %282 = tail call i32 (ptr, ptr, ...) @fprintf(ptr noundef %279, ptr noundef nonnull @.str.5, double noundef %281) #8
  %283 = add nuw nsw i64 %270, 1
  %284 = icmp eq i64 %283, 1300
  br i1 %284, label %285, label %269, !llvm.loop !24

285:                                              ; preds = %278
  %286 = add nuw nsw i64 %267, 1
  %287 = icmp eq i64 %286, 1300
  br i1 %287, label %288, label %266, !llvm.loop !25

288:                                              ; preds = %285
  %289 = load ptr, ptr @stderr, align 8, !tbaa !22
  %290 = tail call i32 (ptr, ptr, ...) @fprintf(ptr noundef %289, ptr noundef nonnull @.str.6, ptr noundef nonnull @.str.3) #8
  %291 = load ptr, ptr @stderr, align 8, !tbaa !22
  %292 = tail call i64 @fwrite(ptr nonnull @.str.7, i64 22, i64 1, ptr %291) #8
  br label %293

293:                                              ; preds = %288, %257, %255
  tail call void @free(ptr noundef nonnull %3) #7
  tail call void @free(ptr noundef %5) #7
  ret i32 0
}

declare ptr @polybench_alloc_data(i64 noundef, i32 noundef) local_unnamed_addr #1

declare void @polybench_timer_start(...) local_unnamed_addr #1

declare void @polybench_timer_stop(...) local_unnamed_addr #1

declare void @polybench_timer_print(...) local_unnamed_addr #1

; Function Attrs: mustprogress nounwind willreturn allockind("free") memory(argmem: readwrite, inaccessiblemem: readwrite)
declare void @free(ptr allocptr nocapture noundef) local_unnamed_addr #2

; Function Attrs: mustprogress nocallback nofree nosync nounwind speculatable willreturn memory(none)
declare double @llvm.fmuladd.f64(double, double, double) #3

; Function Attrs: nofree nounwind
declare noundef i32 @fprintf(ptr nocapture noundef, ptr nocapture noundef readonly, ...) local_unnamed_addr #4

; Function Attrs: nofree nounwind
declare noundef i64 @fwrite(ptr nocapture noundef, i64 noundef, i64 noundef, ptr nocapture noundef) local_unnamed_addr #5

; Function Attrs: nofree nounwind
declare noundef i32 @fputc(i32 noundef, ptr nocapture noundef) local_unnamed_addr #5

; Function Attrs: nocallback nofree nosync nounwind speculatable willreturn memory(none)
declare <2 x double> @llvm.fmuladd.v2f64(<2 x double>, <2 x double>, <2 x double>) #6

attributes #0 = { nounwind uwtable "min-legal-vector-width"="0" "no-trapping-math"="true" "stack-protector-buffer-size"="8" "target-cpu"="x86-64" "target-features"="+cmov,+cx8,+fxsr,+mmx,+sse,+sse2,+x87" "tune-cpu"="generic" }
attributes #1 = { "no-trapping-math"="true" "stack-protector-buffer-size"="8" "target-cpu"="x86-64" "target-features"="+cmov,+cx8,+fxsr,+mmx,+sse,+sse2,+x87" "tune-cpu"="generic" }
attributes #2 = { mustprogress nounwind willreturn allockind("free") memory(argmem: readwrite, inaccessiblemem: readwrite) "alloc-family"="malloc" "no-trapping-math"="true" "stack-protector-buffer-size"="8" "target-cpu"="x86-64" "target-features"="+cmov,+cx8,+fxsr,+mmx,+sse,+sse2,+x87" "tune-cpu"="generic" }
attributes #3 = { mustprogress nocallback nofree nosync nounwind speculatable willreturn memory(none) }
attributes #4 = { nofree nounwind "no-trapping-math"="true" "stack-protector-buffer-size"="8" "target-cpu"="x86-64" "target-features"="+cmov,+cx8,+fxsr,+mmx,+sse,+sse2,+x87" "tune-cpu"="generic" }
attributes #5 = { nofree nounwind }
attributes #6 = { nocallback nofree nosync nounwind speculatable willreturn memory(none) }
attributes #7 = { nounwind }
attributes #8 = { cold }

!llvm.module.flags = !{!0, !1, !2, !3}
!llvm.ident = !{!4}

!0 = !{i32 1, !"wchar_size", i32 4}
!1 = !{i32 8, !"PIC Level", i32 2}
!2 = !{i32 7, !"PIE Level", i32 2}
!3 = !{i32 7, !"uwtable", i32 2}
!4 = !{!"clang version 17.0.6 (https://github.com/conda-forge/clangdev-feedstock 8d7a58135ca9bf5ee26df8d4df19e052c3446255)"}
!5 = !{!6, !6, i64 0}
!6 = !{!"double", !7, i64 0}
!7 = !{!"omnipotent char", !8, i64 0}
!8 = !{!"Simple C/C++ TBAA"}
!9 = distinct !{!9, !10, !11, !12}
!10 = !{!"llvm.loop.mustprogress"}
!11 = !{!"llvm.loop.isvectorized", i32 1}
!12 = !{!"llvm.loop.unroll.runtime.disable"}
!13 = distinct !{!13, !10, !11}
!14 = distinct !{!14, !10}
!15 = distinct !{!15, !10, !11, !12}
!16 = distinct !{!16, !10, !11}
!17 = distinct !{!17, !10}
!18 = distinct !{!18, !10, !11, !12}
!19 = distinct !{!19, !10, !11}
!20 = distinct !{!20, !10}
!21 = distinct !{!21, !10}
!22 = !{!23, !23, i64 0}
!23 = !{!"any pointer", !7, i64 0}
!24 = distinct !{!24, !10}
!25 = distinct !{!25, !10}
