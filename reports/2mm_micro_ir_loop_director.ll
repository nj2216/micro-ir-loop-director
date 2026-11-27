; ModuleID = '/home/jeevan/polybench/polybench-c-4.2.1-beta/linear-algebra/kernels/2mm/2mm.c'
source_filename = "/home/jeevan/polybench/polybench-c-4.2.1-beta/linear-algebra/kernels/2mm/2mm.c"
target datalayout = "e-m:e-p270:32:32-p271:32:32-p272:64:64-i64:64-f80:128-n8:16:32:64-S128"
target triple = "x86_64-conda-linux-gnu"

@stderr = external local_unnamed_addr global ptr, align 8
@.str.1 = private unnamed_addr constant [23 x i8] c"==BEGIN DUMP_ARRAYS==\0A\00", align 1
@.str.2 = private unnamed_addr constant [15 x i8] c"begin dump: %s\00", align 1
@.str.3 = private unnamed_addr constant [2 x i8] c"D\00", align 1
@.str.5 = private unnamed_addr constant [8 x i8] c"%0.2lf \00", align 1
@.str.6 = private unnamed_addr constant [17 x i8] c"\0Aend   dump: %s\0A\00", align 1
@.str.7 = private unnamed_addr constant [23 x i8] c"==END   DUMP_ARRAYS==\0A\00", align 1

; Function Attrs: nounwind uwtable
define dso_local i32 @main(i32 noundef %0, ptr nocapture noundef readonly %1) local_unnamed_addr #0 {
  %3 = tail call ptr @polybench_alloc_data(i64 noundef 720000, i32 noundef 8) #6
  %4 = tail call ptr @polybench_alloc_data(i64 noundef 880000, i32 noundef 8) #6
  %5 = tail call ptr @polybench_alloc_data(i64 noundef 990000, i32 noundef 8) #6
  %6 = tail call ptr @polybench_alloc_data(i64 noundef 1080000, i32 noundef 8) #6
  %7 = tail call ptr @polybench_alloc_data(i64 noundef 960000, i32 noundef 8) #6
  %8 = getelementptr double, ptr %4, i64 -3
  br label %9

9:                                                ; preds = %2, %54
  %10 = phi i64 [ 0, %2 ], [ %83, %54 ]
  %11 = insertelement <2 x i64> poison, i64 %10, i64 0
  %12 = shufflevector <2 x i64> %11, <2 x i64> poison, <2 x i32> zeroinitializer
  br label %13

13:                                               ; preds = %13, %9
  %14 = phi i64 [ 0, %9 ], [ %51, %13 ]
  %15 = phi <2 x i64> [ <i64 0, i64 4>, %9 ], [ %52, %13 ]
  %16 = shl i64 %14, 2
  %17 = mul nuw nsw <2 x i64> %15, %12
  %18 = trunc <2 x i64> %17 to <2 x i32>
  %19 = or <2 x i32> %18, <i32 1, i32 1>
  %20 = urem <2 x i32> %19, <i32 800, i32 800>
  %21 = sitofp <2 x i32> %20 to <2 x double>
  %22 = fdiv <2 x double> %21, <double 8.000000e+02, double 8.000000e+02>
  %23 = insertelement <2 x i64> poison, i64 %16, i64 0
  %24 = shufflevector <2 x i64> %23, <2 x i64> poison, <2 x i32> zeroinitializer
  %25 = or <2 x i64> %24, <i64 1, i64 5>
  %26 = mul nuw nsw <2 x i64> %25, %12
  %27 = trunc <2 x i64> %26 to <2 x i32>
  %28 = add <2 x i32> %27, <i32 1, i32 1>
  %29 = urem <2 x i32> %28, <i32 800, i32 800>
  %30 = sitofp <2 x i32> %29 to <2 x double>
  %31 = fdiv <2 x double> %30, <double 8.000000e+02, double 8.000000e+02>
  %32 = or <2 x i64> %24, <i64 2, i64 6>
  %33 = mul nuw nsw <2 x i64> %32, %12
  %34 = trunc <2 x i64> %33 to <2 x i32>
  %35 = or <2 x i32> %34, <i32 1, i32 1>
  %36 = urem <2 x i32> %35, <i32 800, i32 800>
  %37 = sitofp <2 x i32> %36 to <2 x double>
  %38 = fdiv <2 x double> %37, <double 8.000000e+02, double 8.000000e+02>
  %39 = or <2 x i64> %24, <i64 3, i64 7>
  %40 = mul nuw nsw <2 x i64> %39, %12
  %41 = trunc <2 x i64> %40 to <2 x i32>
  %42 = add <2 x i32> %41, <i32 1, i32 1>
  %43 = urem <2 x i32> %42, <i32 800, i32 800>
  %44 = sitofp <2 x i32> %43 to <2 x double>
  %45 = fdiv <2 x double> %44, <double 8.000000e+02, double 8.000000e+02>
  %46 = extractelement <2 x i64> %39, i64 0
  %47 = getelementptr [1100 x double], ptr %8, i64 %10, i64 %46
  %48 = shufflevector <2 x double> %22, <2 x double> %31, <4 x i32> <i32 0, i32 1, i32 2, i32 3>
  %49 = shufflevector <2 x double> %38, <2 x double> %45, <4 x i32> <i32 0, i32 1, i32 2, i32 3>
  %50 = shufflevector <4 x double> %48, <4 x double> %49, <8 x i32> <i32 0, i32 2, i32 4, i32 6, i32 1, i32 3, i32 5, i32 7>
  store <8 x double> %50, ptr %47, align 8, !tbaa !5
  %51 = add nuw i64 %14, 2
  %52 = add <2 x i64> %15, <i64 8, i64 8>
  %53 = icmp eq i64 %51, 274
  br i1 %53, label %54, label %13, !llvm.loop !9

54:                                               ; preds = %13
  %55 = trunc i64 %10 to i32
  %56 = mul i32 %55, 1096
  %57 = or i32 %56, 1
  %58 = urem i32 %57, 800
  %59 = sitofp i32 %58 to double
  %60 = fdiv double %59, 8.000000e+02
  %61 = getelementptr inbounds [1100 x double], ptr %4, i64 %10, i64 1096
  store double %60, ptr %61, align 8, !tbaa !5
  %62 = trunc i64 %10 to i32
  %63 = mul i32 %62, 1097
  %64 = add i32 %63, 1
  %65 = urem i32 %64, 800
  %66 = sitofp i32 %65 to double
  %67 = fdiv double %66, 8.000000e+02
  %68 = getelementptr inbounds [1100 x double], ptr %4, i64 %10, i64 1097
  store double %67, ptr %68, align 8, !tbaa !5
  %69 = trunc i64 %10 to i32
  %70 = mul i32 %69, 1098
  %71 = or i32 %70, 1
  %72 = urem i32 %71, 800
  %73 = sitofp i32 %72 to double
  %74 = fdiv double %73, 8.000000e+02
  %75 = getelementptr inbounds [1100 x double], ptr %4, i64 %10, i64 1098
  store double %74, ptr %75, align 8, !tbaa !5
  %76 = trunc i64 %10 to i32
  %77 = mul i32 %76, 1099
  %78 = add i32 %77, 1
  %79 = urem i32 %78, 800
  %80 = sitofp i32 %79 to double
  %81 = fdiv double %80, 8.000000e+02
  %82 = getelementptr inbounds [1100 x double], ptr %4, i64 %10, i64 1099
  store double %81, ptr %82, align 8, !tbaa !5
  %83 = add nuw nsw i64 %10, 1
  %84 = icmp eq i64 %83, 800
  br i1 %84, label %85, label %9, !llvm.loop !13

85:                                               ; preds = %54
  %86 = getelementptr double, ptr %5, i64 -3
  br label %87

87:                                               ; preds = %85, %129
  %88 = phi i64 [ %154, %129 ], [ 0, %85 ]
  %89 = insertelement <2 x i64> poison, i64 %88, i64 0
  %90 = shufflevector <2 x i64> %89, <2 x i64> poison, <2 x i32> zeroinitializer
  br label %91

91:                                               ; preds = %91, %87
  %92 = phi i64 [ 0, %87 ], [ %126, %91 ]
  %93 = phi <2 x i64> [ <i64 0, i64 4>, %87 ], [ %127, %91 ]
  %94 = shl i64 %92, 2
  %95 = insertelement <2 x i64> poison, i64 %94, i64 0
  %96 = shufflevector <2 x i64> %95, <2 x i64> poison, <2 x i32> zeroinitializer
  %97 = or <2 x i64> %96, <i64 1, i64 5>
  %98 = mul nuw nsw <2 x i64> %97, %90
  %99 = trunc <2 x i64> %98 to <2 x i32>
  %100 = urem <2 x i32> %99, <i32 900, i32 900>
  %101 = sitofp <2 x i32> %100 to <2 x double>
  %102 = fdiv <2 x double> %101, <double 9.000000e+02, double 9.000000e+02>
  %103 = or <2 x i64> %96, <i64 2, i64 6>
  %104 = mul nuw nsw <2 x i64> %103, %90
  %105 = trunc <2 x i64> %104 to <2 x i32>
  %106 = urem <2 x i32> %105, <i32 900, i32 900>
  %107 = sitofp <2 x i32> %106 to <2 x double>
  %108 = fdiv <2 x double> %107, <double 9.000000e+02, double 9.000000e+02>
  %109 = or <2 x i64> %96, <i64 3, i64 7>
  %110 = mul nuw nsw <2 x i64> %109, %90
  %111 = trunc <2 x i64> %110 to <2 x i32>
  %112 = urem <2 x i32> %111, <i32 900, i32 900>
  %113 = sitofp <2 x i32> %112 to <2 x double>
  %114 = fdiv <2 x double> %113, <double 9.000000e+02, double 9.000000e+02>
  %115 = add nuw nsw <2 x i64> %93, <i64 4, i64 4>
  %116 = mul nuw nsw <2 x i64> %115, %90
  %117 = trunc <2 x i64> %116 to <2 x i32>
  %118 = urem <2 x i32> %117, <i32 900, i32 900>
  %119 = sitofp <2 x i32> %118 to <2 x double>
  %120 = fdiv <2 x double> %119, <double 9.000000e+02, double 9.000000e+02>
  %121 = extractelement <2 x i64> %109, i64 0
  %122 = getelementptr [900 x double], ptr %86, i64 %88, i64 %121
  %123 = shufflevector <2 x double> %102, <2 x double> %108, <4 x i32> <i32 0, i32 1, i32 2, i32 3>
  %124 = shufflevector <2 x double> %114, <2 x double> %120, <4 x i32> <i32 0, i32 1, i32 2, i32 3>
  %125 = shufflevector <4 x double> %123, <4 x double> %124, <8 x i32> <i32 0, i32 2, i32 4, i32 6, i32 1, i32 3, i32 5, i32 7>
  store <8 x double> %125, ptr %122, align 8, !tbaa !5
  %126 = add nuw i64 %92, 2
  %127 = add <2 x i64> %93, <i64 8, i64 8>
  %128 = icmp eq i64 %126, 224
  br i1 %128, label %129, label %91, !llvm.loop !14

129:                                              ; preds = %91
  %130 = trunc i64 %88 to i32
  %131 = mul i32 %130, 897
  %132 = urem i32 %131, 900
  %133 = sitofp i32 %132 to double
  %134 = fdiv double %133, 9.000000e+02
  %135 = getelementptr inbounds [900 x double], ptr %5, i64 %88, i64 896
  store double %134, ptr %135, align 8, !tbaa !5
  %136 = trunc i64 %88 to i32
  %137 = mul i32 %136, 898
  %138 = urem i32 %137, 900
  %139 = sitofp i32 %138 to double
  %140 = fdiv double %139, 9.000000e+02
  %141 = getelementptr inbounds [900 x double], ptr %5, i64 %88, i64 897
  store double %140, ptr %141, align 8, !tbaa !5
  %142 = trunc i64 %88 to i32
  %143 = mul i32 %142, 899
  %144 = urem i32 %143, 900
  %145 = sitofp i32 %144 to double
  %146 = fdiv double %145, 9.000000e+02
  %147 = getelementptr inbounds [900 x double], ptr %5, i64 %88, i64 898
  store double %146, ptr %147, align 8, !tbaa !5
  %148 = trunc i64 %88 to i32
  %149 = mul i32 %148, 900
  %150 = urem i32 %149, 900
  %151 = sitofp i32 %150 to double
  %152 = fdiv double %151, 9.000000e+02
  %153 = getelementptr inbounds [900 x double], ptr %5, i64 %88, i64 899
  store double %152, ptr %153, align 8, !tbaa !5
  %154 = add nuw nsw i64 %88, 1
  %155 = icmp eq i64 %154, 1100
  br i1 %155, label %156, label %87, !llvm.loop !15

156:                                              ; preds = %129
  %157 = getelementptr double, ptr %6, i64 -3
  br label %158

158:                                              ; preds = %156, %204
  %159 = phi i64 [ %205, %204 ], [ 0, %156 ]
  %160 = insertelement <2 x i64> poison, i64 %159, i64 0
  %161 = shufflevector <2 x i64> %160, <2 x i64> poison, <2 x i32> zeroinitializer
  br label %162

162:                                              ; preds = %162, %158
  %163 = phi i64 [ 0, %158 ], [ %201, %162 ]
  %164 = phi <2 x i64> [ <i64 0, i64 4>, %158 ], [ %202, %162 ]
  %165 = shl i64 %163, 2
  %166 = insertelement <2 x i64> poison, i64 %165, i64 0
  %167 = shufflevector <2 x i64> %166, <2 x i64> poison, <2 x i32> zeroinitializer
  %168 = or <2 x i64> %167, <i64 3, i64 7>
  %169 = mul nuw nsw <2 x i64> %168, %161
  %170 = trunc <2 x i64> %169 to <2 x i32>
  %171 = add <2 x i32> %170, <i32 1, i32 1>
  %172 = urem <2 x i32> %171, <i32 1200, i32 1200>
  %173 = sitofp <2 x i32> %172 to <2 x double>
  %174 = fdiv <2 x double> %173, <double 1.200000e+03, double 1.200000e+03>
  %175 = add nuw nsw <2 x i64> %164, <i64 4, i64 4>
  %176 = mul nuw nsw <2 x i64> %175, %161
  %177 = trunc <2 x i64> %176 to <2 x i32>
  %178 = or <2 x i32> %177, <i32 1, i32 1>
  %179 = urem <2 x i32> %178, <i32 1200, i32 1200>
  %180 = sitofp <2 x i32> %179 to <2 x double>
  %181 = fdiv <2 x double> %180, <double 1.200000e+03, double 1.200000e+03>
  %182 = add nuw nsw <2 x i64> %164, <i64 5, i64 5>
  %183 = mul nuw nsw <2 x i64> %182, %161
  %184 = trunc <2 x i64> %183 to <2 x i32>
  %185 = add <2 x i32> %184, <i32 1, i32 1>
  %186 = urem <2 x i32> %185, <i32 1200, i32 1200>
  %187 = sitofp <2 x i32> %186 to <2 x double>
  %188 = fdiv <2 x double> %187, <double 1.200000e+03, double 1.200000e+03>
  %189 = add nuw nsw <2 x i64> %164, <i64 6, i64 6>
  %190 = mul nuw nsw <2 x i64> %189, %161
  %191 = trunc <2 x i64> %190 to <2 x i32>
  %192 = or <2 x i32> %191, <i32 1, i32 1>
  %193 = urem <2 x i32> %192, <i32 1200, i32 1200>
  %194 = sitofp <2 x i32> %193 to <2 x double>
  %195 = fdiv <2 x double> %194, <double 1.200000e+03, double 1.200000e+03>
  %196 = extractelement <2 x i64> %168, i64 0
  %197 = getelementptr [1200 x double], ptr %157, i64 %159, i64 %196
  %198 = shufflevector <2 x double> %174, <2 x double> %181, <4 x i32> <i32 0, i32 1, i32 2, i32 3>
  %199 = shufflevector <2 x double> %188, <2 x double> %195, <4 x i32> <i32 0, i32 1, i32 2, i32 3>
  %200 = shufflevector <4 x double> %198, <4 x double> %199, <8 x i32> <i32 0, i32 2, i32 4, i32 6, i32 1, i32 3, i32 5, i32 7>
  store <8 x double> %200, ptr %197, align 8, !tbaa !5
  %201 = add nuw i64 %163, 2
  %202 = add <2 x i64> %164, <i64 8, i64 8>
  %203 = icmp eq i64 %201, 300
  br i1 %203, label %204, label %162, !llvm.loop !16

204:                                              ; preds = %162
  %205 = add nuw nsw i64 %159, 1
  %206 = icmp eq i64 %205, 900
  br i1 %206, label %207, label %158, !llvm.loop !17

207:                                              ; preds = %204
  %208 = getelementptr double, ptr %7, i64 -3
  br label %209

209:                                              ; preds = %207, %251
  %210 = phi i64 [ %252, %251 ], [ 0, %207 ]
  %211 = insertelement <2 x i64> poison, i64 %210, i64 0
  %212 = shufflevector <2 x i64> %211, <2 x i64> poison, <2 x i32> zeroinitializer
  br label %213

213:                                              ; preds = %213, %209
  %214 = phi i64 [ 0, %209 ], [ %248, %213 ]
  %215 = phi <2 x i64> [ <i64 0, i64 4>, %209 ], [ %249, %213 ]
  %216 = shl i64 %214, 2
  %217 = insertelement <2 x i64> poison, i64 %216, i64 0
  %218 = shufflevector <2 x i64> %217, <2 x i64> poison, <2 x i32> zeroinitializer
  %219 = or <2 x i64> %218, <i64 2, i64 6>
  %220 = mul nuw nsw <2 x i64> %219, %212
  %221 = trunc <2 x i64> %220 to <2 x i32>
  %222 = urem <2 x i32> %221, <i32 1100, i32 1100>
  %223 = sitofp <2 x i32> %222 to <2 x double>
  %224 = fdiv <2 x double> %223, <double 1.100000e+03, double 1.100000e+03>
  %225 = or <2 x i64> %218, <i64 3, i64 7>
  %226 = mul nuw nsw <2 x i64> %225, %212
  %227 = trunc <2 x i64> %226 to <2 x i32>
  %228 = urem <2 x i32> %227, <i32 1100, i32 1100>
  %229 = sitofp <2 x i32> %228 to <2 x double>
  %230 = fdiv <2 x double> %229, <double 1.100000e+03, double 1.100000e+03>
  %231 = add nuw nsw <2 x i64> %215, <i64 4, i64 4>
  %232 = mul nuw nsw <2 x i64> %231, %212
  %233 = trunc <2 x i64> %232 to <2 x i32>
  %234 = urem <2 x i32> %233, <i32 1100, i32 1100>
  %235 = sitofp <2 x i32> %234 to <2 x double>
  %236 = fdiv <2 x double> %235, <double 1.100000e+03, double 1.100000e+03>
  %237 = add nuw nsw <2 x i64> %215, <i64 5, i64 5>
  %238 = mul nuw nsw <2 x i64> %237, %212
  %239 = trunc <2 x i64> %238 to <2 x i32>
  %240 = urem <2 x i32> %239, <i32 1100, i32 1100>
  %241 = sitofp <2 x i32> %240 to <2 x double>
  %242 = fdiv <2 x double> %241, <double 1.100000e+03, double 1.100000e+03>
  %243 = extractelement <2 x i64> %225, i64 0
  %244 = getelementptr [1200 x double], ptr %208, i64 %210, i64 %243
  %245 = shufflevector <2 x double> %224, <2 x double> %230, <4 x i32> <i32 0, i32 1, i32 2, i32 3>
  %246 = shufflevector <2 x double> %236, <2 x double> %242, <4 x i32> <i32 0, i32 1, i32 2, i32 3>
  %247 = shufflevector <4 x double> %245, <4 x double> %246, <8 x i32> <i32 0, i32 2, i32 4, i32 6, i32 1, i32 3, i32 5, i32 7>
  store <8 x double> %247, ptr %244, align 8, !tbaa !5
  %248 = add nuw i64 %214, 2
  %249 = add <2 x i64> %215, <i64 8, i64 8>
  %250 = icmp eq i64 %248, 300
  br i1 %250, label %251, label %213, !llvm.loop !18

251:                                              ; preds = %213
  %252 = add nuw nsw i64 %210, 1
  %253 = icmp eq i64 %252, 800
  br i1 %253, label %254, label %209, !llvm.loop !19

254:                                              ; preds = %251
  tail call void (...) @polybench_timer_start() #6
  br label %255

255:                                              ; preds = %295, %254
  %256 = phi i64 [ 0, %254 ], [ %296, %295 ]
  br label %257

257:                                              ; preds = %292, %255
  %258 = phi i64 [ 0, %255 ], [ %293, %292 ]
  %259 = getelementptr inbounds [900 x double], ptr %3, i64 %256, i64 %258
  store double 0.000000e+00, ptr %259, align 8, !tbaa !5
  br label %260

260:                                              ; preds = %260, %257
  %261 = phi i64 [ 0, %257 ], [ %290, %260 ]
  %262 = phi double [ 0.000000e+00, %257 ], [ %289, %260 ]
  %263 = getelementptr inbounds [1100 x double], ptr %4, i64 %256, i64 %261
  %264 = load double, ptr %263, align 8, !tbaa !5
  %265 = fmul double %264, 1.500000e+00
  %266 = getelementptr inbounds [900 x double], ptr %5, i64 %261, i64 %258
  %267 = load double, ptr %266, align 8, !tbaa !5
  %268 = tail call double @llvm.fmuladd.f64(double %265, double %267, double %262)
  store double %268, ptr %259, align 8, !tbaa !5
  %269 = or i64 %261, 1
  %270 = getelementptr inbounds [1100 x double], ptr %4, i64 %256, i64 %269
  %271 = load double, ptr %270, align 8, !tbaa !5
  %272 = fmul double %271, 1.500000e+00
  %273 = getelementptr inbounds [900 x double], ptr %5, i64 %269, i64 %258
  %274 = load double, ptr %273, align 8, !tbaa !5
  %275 = tail call double @llvm.fmuladd.f64(double %272, double %274, double %268)
  store double %275, ptr %259, align 8, !tbaa !5
  %276 = or i64 %261, 2
  %277 = getelementptr inbounds [1100 x double], ptr %4, i64 %256, i64 %276
  %278 = load double, ptr %277, align 8, !tbaa !5
  %279 = fmul double %278, 1.500000e+00
  %280 = getelementptr inbounds [900 x double], ptr %5, i64 %276, i64 %258
  %281 = load double, ptr %280, align 8, !tbaa !5
  %282 = tail call double @llvm.fmuladd.f64(double %279, double %281, double %275)
  store double %282, ptr %259, align 8, !tbaa !5
  %283 = or i64 %261, 3
  %284 = getelementptr inbounds [1100 x double], ptr %4, i64 %256, i64 %283
  %285 = load double, ptr %284, align 8, !tbaa !5
  %286 = fmul double %285, 1.500000e+00
  %287 = getelementptr inbounds [900 x double], ptr %5, i64 %283, i64 %258
  %288 = load double, ptr %287, align 8, !tbaa !5
  %289 = tail call double @llvm.fmuladd.f64(double %286, double %288, double %282)
  store double %289, ptr %259, align 8, !tbaa !5
  %290 = add nuw nsw i64 %261, 4
  %291 = icmp ult i64 %261, 1096
  br i1 %291, label %260, label %292, !llvm.loop !20

292:                                              ; preds = %260
  %293 = add nuw nsw i64 %258, 1
  %294 = icmp eq i64 %293, 900
  br i1 %294, label %295, label %257, !llvm.loop !21

295:                                              ; preds = %292
  %296 = add nuw nsw i64 %256, 1
  %297 = icmp eq i64 %296, 800
  br i1 %297, label %298, label %255, !llvm.loop !22

298:                                              ; preds = %295, %336
  %299 = phi i64 [ %337, %336 ], [ 0, %295 ]
  br label %300

300:                                              ; preds = %333, %298
  %301 = phi i64 [ 0, %298 ], [ %334, %333 ]
  %302 = getelementptr inbounds [1200 x double], ptr %7, i64 %299, i64 %301
  %303 = load double, ptr %302, align 8, !tbaa !5
  %304 = fmul double %303, 1.200000e+00
  store double %304, ptr %302, align 8, !tbaa !5
  br label %305

305:                                              ; preds = %305, %300
  %306 = phi i64 [ 0, %300 ], [ %331, %305 ]
  %307 = phi double [ %304, %300 ], [ %330, %305 ]
  %308 = getelementptr inbounds [900 x double], ptr %3, i64 %299, i64 %306
  %309 = load double, ptr %308, align 8, !tbaa !5
  %310 = getelementptr inbounds [1200 x double], ptr %6, i64 %306, i64 %301
  %311 = load double, ptr %310, align 8, !tbaa !5
  %312 = tail call double @llvm.fmuladd.f64(double %309, double %311, double %307)
  store double %312, ptr %302, align 8, !tbaa !5
  %313 = or i64 %306, 1
  %314 = getelementptr inbounds [900 x double], ptr %3, i64 %299, i64 %313
  %315 = load double, ptr %314, align 8, !tbaa !5
  %316 = getelementptr inbounds [1200 x double], ptr %6, i64 %313, i64 %301
  %317 = load double, ptr %316, align 8, !tbaa !5
  %318 = tail call double @llvm.fmuladd.f64(double %315, double %317, double %312)
  store double %318, ptr %302, align 8, !tbaa !5
  %319 = or i64 %306, 2
  %320 = getelementptr inbounds [900 x double], ptr %3, i64 %299, i64 %319
  %321 = load double, ptr %320, align 8, !tbaa !5
  %322 = getelementptr inbounds [1200 x double], ptr %6, i64 %319, i64 %301
  %323 = load double, ptr %322, align 8, !tbaa !5
  %324 = tail call double @llvm.fmuladd.f64(double %321, double %323, double %318)
  store double %324, ptr %302, align 8, !tbaa !5
  %325 = or i64 %306, 3
  %326 = getelementptr inbounds [900 x double], ptr %3, i64 %299, i64 %325
  %327 = load double, ptr %326, align 8, !tbaa !5
  %328 = getelementptr inbounds [1200 x double], ptr %6, i64 %325, i64 %301
  %329 = load double, ptr %328, align 8, !tbaa !5
  %330 = tail call double @llvm.fmuladd.f64(double %327, double %329, double %324)
  store double %330, ptr %302, align 8, !tbaa !5
  %331 = add nuw nsw i64 %306, 4
  %332 = icmp ult i64 %306, 896
  br i1 %332, label %305, label %333, !llvm.loop !23

333:                                              ; preds = %305
  %334 = add nuw nsw i64 %301, 1
  %335 = icmp eq i64 %334, 1200
  br i1 %335, label %336, label %300, !llvm.loop !24

336:                                              ; preds = %333
  %337 = add nuw nsw i64 %299, 1
  %338 = icmp eq i64 %337, 800
  br i1 %338, label %339, label %298, !llvm.loop !25

339:                                              ; preds = %336
  tail call void (...) @polybench_timer_stop() #6
  tail call void (...) @polybench_timer_print() #6
  %340 = icmp sgt i32 %0, 42
  br i1 %340, label %341, label %377

341:                                              ; preds = %339
  %342 = load ptr, ptr %1, align 8, !tbaa !26
  %343 = load i8, ptr %342, align 1
  %344 = icmp eq i8 %343, 0
  br i1 %344, label %345, label %377

345:                                              ; preds = %341
  %346 = load ptr, ptr @stderr, align 8, !tbaa !26
  %347 = tail call i64 @fwrite(ptr nonnull @.str.1, i64 22, i64 1, ptr %346) #7
  %348 = load ptr, ptr @stderr, align 8, !tbaa !26
  %349 = tail call i32 (ptr, ptr, ...) @fprintf(ptr noundef %348, ptr noundef nonnull @.str.2, ptr noundef nonnull @.str.3) #7
  br label %350

350:                                              ; preds = %369, %345
  %351 = phi i64 [ 0, %345 ], [ %370, %369 ]
  %352 = mul nuw nsw i64 %351, 800
  br label %353

353:                                              ; preds = %362, %350
  %354 = phi i64 [ 0, %350 ], [ %367, %362 ]
  %355 = add nuw nsw i64 %354, %352
  %356 = trunc i64 %355 to i32
  %357 = urem i32 %356, 20
  %358 = icmp eq i32 %357, 0
  br i1 %358, label %359, label %362

359:                                              ; preds = %353
  %360 = load ptr, ptr @stderr, align 8, !tbaa !26
  %361 = tail call i32 @fputc(i32 10, ptr %360)
  br label %362

362:                                              ; preds = %359, %353
  %363 = load ptr, ptr @stderr, align 8, !tbaa !26
  %364 = getelementptr inbounds [1200 x double], ptr %7, i64 %351, i64 %354
  %365 = load double, ptr %364, align 8, !tbaa !5
  %366 = tail call i32 (ptr, ptr, ...) @fprintf(ptr noundef %363, ptr noundef nonnull @.str.5, double noundef %365) #7
  %367 = add nuw nsw i64 %354, 1
  %368 = icmp eq i64 %367, 1200
  br i1 %368, label %369, label %353, !llvm.loop !28

369:                                              ; preds = %362
  %370 = add nuw nsw i64 %351, 1
  %371 = icmp eq i64 %370, 800
  br i1 %371, label %372, label %350, !llvm.loop !29

372:                                              ; preds = %369
  %373 = load ptr, ptr @stderr, align 8, !tbaa !26
  %374 = tail call i32 (ptr, ptr, ...) @fprintf(ptr noundef %373, ptr noundef nonnull @.str.6, ptr noundef nonnull @.str.3) #7
  %375 = load ptr, ptr @stderr, align 8, !tbaa !26
  %376 = tail call i64 @fwrite(ptr nonnull @.str.7, i64 22, i64 1, ptr %375) #7
  br label %377

377:                                              ; preds = %372, %341, %339
  tail call void @free(ptr noundef %3) #6
  tail call void @free(ptr noundef %4) #6
  tail call void @free(ptr noundef %5) #6
  tail call void @free(ptr noundef %6) #6
  tail call void @free(ptr noundef nonnull %7) #6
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

attributes #0 = { nounwind uwtable "min-legal-vector-width"="0" "no-trapping-math"="true" "stack-protector-buffer-size"="8" "target-cpu"="x86-64" "target-features"="+cmov,+cx8,+fxsr,+mmx,+sse,+sse2,+x87" "tune-cpu"="generic" }
attributes #1 = { "no-trapping-math"="true" "stack-protector-buffer-size"="8" "target-cpu"="x86-64" "target-features"="+cmov,+cx8,+fxsr,+mmx,+sse,+sse2,+x87" "tune-cpu"="generic" }
attributes #2 = { mustprogress nounwind willreturn allockind("free") memory(argmem: readwrite, inaccessiblemem: readwrite) "alloc-family"="malloc" "no-trapping-math"="true" "stack-protector-buffer-size"="8" "target-cpu"="x86-64" "target-features"="+cmov,+cx8,+fxsr,+mmx,+sse,+sse2,+x87" "tune-cpu"="generic" }
attributes #3 = { mustprogress nocallback nofree nosync nounwind speculatable willreturn memory(none) }
attributes #4 = { nofree nounwind "no-trapping-math"="true" "stack-protector-buffer-size"="8" "target-cpu"="x86-64" "target-features"="+cmov,+cx8,+fxsr,+mmx,+sse,+sse2,+x87" "tune-cpu"="generic" }
attributes #5 = { nofree nounwind }
attributes #6 = { nounwind }
attributes #7 = { cold }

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
!13 = distinct !{!13, !10}
!14 = distinct !{!14, !10, !11, !12}
!15 = distinct !{!15, !10}
!16 = distinct !{!16, !10, !11, !12}
!17 = distinct !{!17, !10}
!18 = distinct !{!18, !10, !11, !12}
!19 = distinct !{!19, !10}
!20 = distinct !{!20, !10}
!21 = distinct !{!21, !10}
!22 = distinct !{!22, !10}
!23 = distinct !{!23, !10}
!24 = distinct !{!24, !10}
!25 = distinct !{!25, !10}
!26 = !{!27, !27, i64 0}
!27 = !{!"any pointer", !7, i64 0}
!28 = distinct !{!28, !10}
!29 = distinct !{!29, !10}
