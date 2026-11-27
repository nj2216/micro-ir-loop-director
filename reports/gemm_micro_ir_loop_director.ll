; ModuleID = '/home/jeevan/polybench/polybench-c-4.2.1-beta/linear-algebra/blas/gemm/gemm.c'
source_filename = "/home/jeevan/polybench/polybench-c-4.2.1-beta/linear-algebra/blas/gemm/gemm.c"
target datalayout = "e-m:e-p270:32:32-p271:32:32-p272:64:64-i64:64-f80:128-n8:16:32:64-S128"
target triple = "x86_64-conda-linux-gnu"

@stderr = external local_unnamed_addr global ptr, align 8
@.str.1 = private unnamed_addr constant [23 x i8] c"==BEGIN DUMP_ARRAYS==\0A\00", align 1
@.str.2 = private unnamed_addr constant [15 x i8] c"begin dump: %s\00", align 1
@.str.3 = private unnamed_addr constant [2 x i8] c"C\00", align 1
@.str.5 = private unnamed_addr constant [8 x i8] c"%0.2lf \00", align 1
@.str.6 = private unnamed_addr constant [17 x i8] c"\0Aend   dump: %s\0A\00", align 1
@.str.7 = private unnamed_addr constant [23 x i8] c"==END   DUMP_ARRAYS==\0A\00", align 1

; Function Attrs: nounwind uwtable
define dso_local i32 @main(i32 noundef %0, ptr nocapture noundef readonly %1) local_unnamed_addr #0 {
  %3 = tail call ptr @polybench_alloc_data(i64 noundef 1100000, i32 noundef 8) #7
  %4 = tail call ptr @polybench_alloc_data(i64 noundef 1200000, i32 noundef 8) #7
  %5 = tail call ptr @polybench_alloc_data(i64 noundef 1320000, i32 noundef 8) #7
  %6 = getelementptr double, ptr %3, i64 -3
  br label %7

7:                                                ; preds = %2, %52
  %8 = phi i64 [ 0, %2 ], [ %81, %52 ]
  %9 = insertelement <2 x i64> poison, i64 %8, i64 0
  %10 = shufflevector <2 x i64> %9, <2 x i64> poison, <2 x i32> zeroinitializer
  br label %11

11:                                               ; preds = %11, %7
  %12 = phi i64 [ 0, %7 ], [ %49, %11 ]
  %13 = phi <2 x i64> [ <i64 0, i64 4>, %7 ], [ %50, %11 ]
  %14 = shl i64 %12, 2
  %15 = mul nuw nsw <2 x i64> %13, %10
  %16 = trunc <2 x i64> %15 to <2 x i32>
  %17 = or <2 x i32> %16, <i32 1, i32 1>
  %18 = urem <2 x i32> %17, <i32 1000, i32 1000>
  %19 = sitofp <2 x i32> %18 to <2 x double>
  %20 = fdiv <2 x double> %19, <double 1.000000e+03, double 1.000000e+03>
  %21 = insertelement <2 x i64> poison, i64 %14, i64 0
  %22 = shufflevector <2 x i64> %21, <2 x i64> poison, <2 x i32> zeroinitializer
  %23 = or <2 x i64> %22, <i64 1, i64 5>
  %24 = mul nuw nsw <2 x i64> %23, %10
  %25 = trunc <2 x i64> %24 to <2 x i32>
  %26 = add <2 x i32> %25, <i32 1, i32 1>
  %27 = urem <2 x i32> %26, <i32 1000, i32 1000>
  %28 = sitofp <2 x i32> %27 to <2 x double>
  %29 = fdiv <2 x double> %28, <double 1.000000e+03, double 1.000000e+03>
  %30 = or <2 x i64> %22, <i64 2, i64 6>
  %31 = mul nuw nsw <2 x i64> %30, %10
  %32 = trunc <2 x i64> %31 to <2 x i32>
  %33 = or <2 x i32> %32, <i32 1, i32 1>
  %34 = urem <2 x i32> %33, <i32 1000, i32 1000>
  %35 = sitofp <2 x i32> %34 to <2 x double>
  %36 = fdiv <2 x double> %35, <double 1.000000e+03, double 1.000000e+03>
  %37 = or <2 x i64> %22, <i64 3, i64 7>
  %38 = mul nuw nsw <2 x i64> %37, %10
  %39 = trunc <2 x i64> %38 to <2 x i32>
  %40 = add <2 x i32> %39, <i32 1, i32 1>
  %41 = urem <2 x i32> %40, <i32 1000, i32 1000>
  %42 = sitofp <2 x i32> %41 to <2 x double>
  %43 = fdiv <2 x double> %42, <double 1.000000e+03, double 1.000000e+03>
  %44 = extractelement <2 x i64> %37, i64 0
  %45 = getelementptr [1100 x double], ptr %6, i64 %8, i64 %44
  %46 = shufflevector <2 x double> %20, <2 x double> %29, <4 x i32> <i32 0, i32 1, i32 2, i32 3>
  %47 = shufflevector <2 x double> %36, <2 x double> %43, <4 x i32> <i32 0, i32 1, i32 2, i32 3>
  %48 = shufflevector <4 x double> %46, <4 x double> %47, <8 x i32> <i32 0, i32 2, i32 4, i32 6, i32 1, i32 3, i32 5, i32 7>
  store <8 x double> %48, ptr %45, align 8, !tbaa !5
  %49 = add nuw i64 %12, 2
  %50 = add <2 x i64> %13, <i64 8, i64 8>
  %51 = icmp eq i64 %49, 274
  br i1 %51, label %52, label %11, !llvm.loop !9

52:                                               ; preds = %11
  %53 = trunc i64 %8 to i32
  %54 = mul i32 %53, 1096
  %55 = or i32 %54, 1
  %56 = urem i32 %55, 1000
  %57 = sitofp i32 %56 to double
  %58 = fdiv double %57, 1.000000e+03
  %59 = getelementptr inbounds [1100 x double], ptr %3, i64 %8, i64 1096
  store double %58, ptr %59, align 8, !tbaa !5
  %60 = trunc i64 %8 to i32
  %61 = mul i32 %60, 1097
  %62 = add i32 %61, 1
  %63 = urem i32 %62, 1000
  %64 = sitofp i32 %63 to double
  %65 = fdiv double %64, 1.000000e+03
  %66 = getelementptr inbounds [1100 x double], ptr %3, i64 %8, i64 1097
  store double %65, ptr %66, align 8, !tbaa !5
  %67 = trunc i64 %8 to i32
  %68 = mul i32 %67, 1098
  %69 = or i32 %68, 1
  %70 = urem i32 %69, 1000
  %71 = sitofp i32 %70 to double
  %72 = fdiv double %71, 1.000000e+03
  %73 = getelementptr inbounds [1100 x double], ptr %3, i64 %8, i64 1098
  store double %72, ptr %73, align 8, !tbaa !5
  %74 = trunc i64 %8 to i32
  %75 = mul i32 %74, 1099
  %76 = add i32 %75, 1
  %77 = urem i32 %76, 1000
  %78 = sitofp i32 %77 to double
  %79 = fdiv double %78, 1.000000e+03
  %80 = getelementptr inbounds [1100 x double], ptr %3, i64 %8, i64 1099
  store double %79, ptr %80, align 8, !tbaa !5
  %81 = add nuw nsw i64 %8, 1
  %82 = icmp eq i64 %81, 1000
  br i1 %82, label %83, label %7, !llvm.loop !13

83:                                               ; preds = %52
  %84 = getelementptr double, ptr %4, i64 -3
  br label %85

85:                                               ; preds = %83, %127
  %86 = phi i64 [ %128, %127 ], [ 0, %83 ]
  %87 = insertelement <2 x i64> poison, i64 %86, i64 0
  %88 = shufflevector <2 x i64> %87, <2 x i64> poison, <2 x i32> zeroinitializer
  br label %89

89:                                               ; preds = %89, %85
  %90 = phi i64 [ 0, %85 ], [ %124, %89 ]
  %91 = phi <2 x i64> [ <i64 0, i64 4>, %85 ], [ %125, %89 ]
  %92 = shl i64 %90, 2
  %93 = insertelement <2 x i64> poison, i64 %92, i64 0
  %94 = shufflevector <2 x i64> %93, <2 x i64> poison, <2 x i32> zeroinitializer
  %95 = or <2 x i64> %94, <i64 1, i64 5>
  %96 = mul nuw nsw <2 x i64> %95, %88
  %97 = trunc <2 x i64> %96 to <2 x i32>
  %98 = urem <2 x i32> %97, <i32 1200, i32 1200>
  %99 = sitofp <2 x i32> %98 to <2 x double>
  %100 = fdiv <2 x double> %99, <double 1.200000e+03, double 1.200000e+03>
  %101 = or <2 x i64> %94, <i64 2, i64 6>
  %102 = mul nuw nsw <2 x i64> %101, %88
  %103 = trunc <2 x i64> %102 to <2 x i32>
  %104 = urem <2 x i32> %103, <i32 1200, i32 1200>
  %105 = sitofp <2 x i32> %104 to <2 x double>
  %106 = fdiv <2 x double> %105, <double 1.200000e+03, double 1.200000e+03>
  %107 = or <2 x i64> %94, <i64 3, i64 7>
  %108 = mul nuw nsw <2 x i64> %107, %88
  %109 = trunc <2 x i64> %108 to <2 x i32>
  %110 = urem <2 x i32> %109, <i32 1200, i32 1200>
  %111 = sitofp <2 x i32> %110 to <2 x double>
  %112 = fdiv <2 x double> %111, <double 1.200000e+03, double 1.200000e+03>
  %113 = add nuw nsw <2 x i64> %91, <i64 4, i64 4>
  %114 = mul nuw nsw <2 x i64> %113, %88
  %115 = trunc <2 x i64> %114 to <2 x i32>
  %116 = urem <2 x i32> %115, <i32 1200, i32 1200>
  %117 = sitofp <2 x i32> %116 to <2 x double>
  %118 = fdiv <2 x double> %117, <double 1.200000e+03, double 1.200000e+03>
  %119 = extractelement <2 x i64> %107, i64 0
  %120 = getelementptr [1200 x double], ptr %84, i64 %86, i64 %119
  %121 = shufflevector <2 x double> %100, <2 x double> %106, <4 x i32> <i32 0, i32 1, i32 2, i32 3>
  %122 = shufflevector <2 x double> %112, <2 x double> %118, <4 x i32> <i32 0, i32 1, i32 2, i32 3>
  %123 = shufflevector <4 x double> %121, <4 x double> %122, <8 x i32> <i32 0, i32 2, i32 4, i32 6, i32 1, i32 3, i32 5, i32 7>
  store <8 x double> %123, ptr %120, align 8, !tbaa !5
  %124 = add nuw i64 %90, 2
  %125 = add <2 x i64> %91, <i64 8, i64 8>
  %126 = icmp eq i64 %124, 300
  br i1 %126, label %127, label %89, !llvm.loop !14

127:                                              ; preds = %89
  %128 = add nuw nsw i64 %86, 1
  %129 = icmp eq i64 %128, 1000
  br i1 %129, label %130, label %85, !llvm.loop !15

130:                                              ; preds = %127
  %131 = getelementptr double, ptr %5, i64 -3
  br label %132

132:                                              ; preds = %130, %174
  %133 = phi i64 [ %195, %174 ], [ 0, %130 ]
  %134 = insertelement <2 x i64> poison, i64 %133, i64 0
  %135 = shufflevector <2 x i64> %134, <2 x i64> poison, <2 x i32> zeroinitializer
  br label %136

136:                                              ; preds = %136, %132
  %137 = phi i64 [ 0, %132 ], [ %171, %136 ]
  %138 = phi <2 x i64> [ <i64 0, i64 4>, %132 ], [ %172, %136 ]
  %139 = shl i64 %137, 2
  %140 = insertelement <2 x i64> poison, i64 %139, i64 0
  %141 = shufflevector <2 x i64> %140, <2 x i64> poison, <2 x i32> zeroinitializer
  %142 = or <2 x i64> %141, <i64 2, i64 6>
  %143 = mul nuw nsw <2 x i64> %142, %135
  %144 = trunc <2 x i64> %143 to <2 x i32>
  %145 = urem <2 x i32> %144, <i32 1100, i32 1100>
  %146 = sitofp <2 x i32> %145 to <2 x double>
  %147 = fdiv <2 x double> %146, <double 1.100000e+03, double 1.100000e+03>
  %148 = or <2 x i64> %141, <i64 3, i64 7>
  %149 = mul nuw nsw <2 x i64> %148, %135
  %150 = trunc <2 x i64> %149 to <2 x i32>
  %151 = urem <2 x i32> %150, <i32 1100, i32 1100>
  %152 = sitofp <2 x i32> %151 to <2 x double>
  %153 = fdiv <2 x double> %152, <double 1.100000e+03, double 1.100000e+03>
  %154 = add nuw nsw <2 x i64> %138, <i64 4, i64 4>
  %155 = mul nuw nsw <2 x i64> %154, %135
  %156 = trunc <2 x i64> %155 to <2 x i32>
  %157 = urem <2 x i32> %156, <i32 1100, i32 1100>
  %158 = sitofp <2 x i32> %157 to <2 x double>
  %159 = fdiv <2 x double> %158, <double 1.100000e+03, double 1.100000e+03>
  %160 = add nuw nsw <2 x i64> %138, <i64 5, i64 5>
  %161 = mul nuw nsw <2 x i64> %160, %135
  %162 = trunc <2 x i64> %161 to <2 x i32>
  %163 = urem <2 x i32> %162, <i32 1100, i32 1100>
  %164 = sitofp <2 x i32> %163 to <2 x double>
  %165 = fdiv <2 x double> %164, <double 1.100000e+03, double 1.100000e+03>
  %166 = extractelement <2 x i64> %148, i64 0
  %167 = getelementptr [1100 x double], ptr %131, i64 %133, i64 %166
  %168 = shufflevector <2 x double> %147, <2 x double> %153, <4 x i32> <i32 0, i32 1, i32 2, i32 3>
  %169 = shufflevector <2 x double> %159, <2 x double> %165, <4 x i32> <i32 0, i32 1, i32 2, i32 3>
  %170 = shufflevector <4 x double> %168, <4 x double> %169, <8 x i32> <i32 0, i32 2, i32 4, i32 6, i32 1, i32 3, i32 5, i32 7>
  store <8 x double> %170, ptr %167, align 8, !tbaa !5
  %171 = add nuw i64 %137, 2
  %172 = add <2 x i64> %138, <i64 8, i64 8>
  %173 = icmp eq i64 %171, 274
  br i1 %173, label %174, label %136, !llvm.loop !16

174:                                              ; preds = %136
  %175 = trunc i64 %133 to i32
  %176 = mul i32 %175, 1098
  %177 = urem i32 %176, 1100
  %178 = sitofp i32 %177 to double
  %179 = fdiv double %178, 1.100000e+03
  %180 = getelementptr inbounds [1100 x double], ptr %5, i64 %133, i64 1096
  store double %179, ptr %180, align 8, !tbaa !5
  %181 = trunc i64 %133 to i32
  %182 = mul i32 %181, 1099
  %183 = urem i32 %182, 1100
  %184 = sitofp i32 %183 to double
  %185 = fdiv double %184, 1.100000e+03
  %186 = getelementptr inbounds [1100 x double], ptr %5, i64 %133, i64 1097
  store double %185, ptr %186, align 8, !tbaa !5
  %187 = getelementptr inbounds [1100 x double], ptr %5, i64 %133, i64 1098
  %188 = trunc i64 %133 to i32
  %189 = insertelement <2 x i32> undef, i32 %188, i64 0
  %190 = shufflevector <2 x i32> %189, <2 x i32> poison, <2 x i32> zeroinitializer
  %191 = mul <2 x i32> %190, <i32 1100, i32 1101>
  %192 = urem <2 x i32> %191, <i32 1100, i32 1100>
  %193 = sitofp <2 x i32> %192 to <2 x double>
  %194 = fdiv <2 x double> %193, <double 1.100000e+03, double 1.100000e+03>
  store <2 x double> %194, ptr %187, align 8, !tbaa !5
  %195 = add nuw nsw i64 %133, 1
  %196 = icmp eq i64 %195, 1200
  br i1 %196, label %197, label %132, !llvm.loop !17

197:                                              ; preds = %174
  tail call void (...) @polybench_timer_start() #7
  br label %198

198:                                              ; preds = %318, %197
  %199 = phi i64 [ 0, %197 ], [ %319, %318 ]
  %200 = mul nuw nsw i64 %199, 8800
  %201 = getelementptr i8, ptr %3, i64 %200
  %202 = add nuw i64 %200, 8800
  %203 = getelementptr i8, ptr %3, i64 %202
  %204 = mul nuw nsw i64 %199, 9600
  %205 = or i64 %204, 8
  br label %206

206:                                              ; preds = %206, %198
  %207 = phi i64 [ 0, %198 ], [ %248, %206 ]
  %208 = shl i64 %207, 2
  %209 = or i64 %208, 4
  %210 = getelementptr inbounds [1100 x double], ptr %3, i64 %199, i64 %208
  %211 = getelementptr inbounds [1100 x double], ptr %3, i64 %199, i64 %209
  %212 = load double, ptr %210, align 8, !tbaa !5
  %213 = load double, ptr %211, align 8, !tbaa !5
  %214 = insertelement <2 x double> poison, double %212, i64 0
  %215 = insertelement <2 x double> %214, double %213, i64 1
  %216 = fmul <2 x double> %215, <double 1.200000e+00, double 1.200000e+00>
  %217 = or i64 %208, 1
  %218 = or i64 %208, 5
  %219 = getelementptr inbounds [1100 x double], ptr %3, i64 %199, i64 %217
  %220 = getelementptr inbounds [1100 x double], ptr %3, i64 %199, i64 %218
  %221 = load double, ptr %219, align 8, !tbaa !5
  %222 = load double, ptr %220, align 8, !tbaa !5
  %223 = insertelement <2 x double> poison, double %221, i64 0
  %224 = insertelement <2 x double> %223, double %222, i64 1
  %225 = fmul <2 x double> %224, <double 1.200000e+00, double 1.200000e+00>
  %226 = or i64 %208, 2
  %227 = or i64 %208, 6
  %228 = getelementptr inbounds [1100 x double], ptr %3, i64 %199, i64 %226
  %229 = getelementptr inbounds [1100 x double], ptr %3, i64 %199, i64 %227
  %230 = load double, ptr %228, align 8, !tbaa !5
  %231 = load double, ptr %229, align 8, !tbaa !5
  %232 = insertelement <2 x double> poison, double %230, i64 0
  %233 = insertelement <2 x double> %232, double %231, i64 1
  %234 = fmul <2 x double> %233, <double 1.200000e+00, double 1.200000e+00>
  %235 = or i64 %208, 3
  %236 = or i64 %208, 7
  %237 = getelementptr inbounds [1100 x double], ptr %3, i64 %199, i64 %235
  %238 = getelementptr inbounds [1100 x double], ptr %3, i64 %199, i64 %236
  %239 = load double, ptr %237, align 8, !tbaa !5
  %240 = load double, ptr %238, align 8, !tbaa !5
  %241 = insertelement <2 x double> poison, double %239, i64 0
  %242 = insertelement <2 x double> %241, double %240, i64 1
  %243 = fmul <2 x double> %242, <double 1.200000e+00, double 1.200000e+00>
  %244 = getelementptr inbounds double, ptr %237, i64 -3
  %245 = shufflevector <2 x double> %216, <2 x double> %225, <4 x i32> <i32 0, i32 1, i32 2, i32 3>
  %246 = shufflevector <2 x double> %234, <2 x double> %243, <4 x i32> <i32 0, i32 1, i32 2, i32 3>
  %247 = shufflevector <4 x double> %245, <4 x double> %246, <8 x i32> <i32 0, i32 2, i32 4, i32 6, i32 1, i32 3, i32 5, i32 7>
  store <8 x double> %247, ptr %244, align 8, !tbaa !5
  %248 = add nuw i64 %207, 2
  %249 = icmp eq i64 %248, 274
  br i1 %249, label %250, label %206, !llvm.loop !18

250:                                              ; preds = %206
  %251 = getelementptr inbounds [1100 x double], ptr %3, i64 %199, i64 1096
  %252 = load <2 x double>, ptr %251, align 8, !tbaa !5
  %253 = fmul <2 x double> %252, <double 1.200000e+00, double 1.200000e+00>
  store <2 x double> %253, ptr %251, align 8, !tbaa !5
  %254 = getelementptr inbounds [1100 x double], ptr %3, i64 %199, i64 1098
  %255 = load <2 x double>, ptr %254, align 8, !tbaa !5
  %256 = fmul <2 x double> %255, <double 1.200000e+00, double 1.200000e+00>
  store <2 x double> %256, ptr %254, align 8, !tbaa !5
  br label %257

257:                                              ; preds = %250, %315
  %258 = phi i64 [ %316, %315 ], [ 0, %250 ]
  %259 = getelementptr inbounds [1200 x double], ptr %4, i64 %199, i64 %258
  %260 = mul nuw nsw i64 %258, 8800
  %261 = add nuw i64 %260, 8800
  %262 = getelementptr i8, ptr %5, i64 %261
  %263 = getelementptr i8, ptr %5, i64 %260
  %264 = shl nuw nsw i64 %258, 3
  %265 = add nuw i64 %205, %264
  %266 = getelementptr i8, ptr %4, i64 %265
  %267 = add nuw i64 %204, %264
  %268 = getelementptr i8, ptr %4, i64 %267
  %269 = icmp ult ptr %201, %266
  %270 = icmp ult ptr %268, %203
  %271 = and i1 %269, %270
  %272 = icmp ult ptr %201, %262
  %273 = icmp ult ptr %263, %203
  %274 = and i1 %272, %273
  %275 = or i1 %271, %274
  br i1 %275, label %296, label %276

276:                                              ; preds = %257
  %277 = load double, ptr %259, align 8, !tbaa !5, !alias.scope !19
  %278 = insertelement <2 x double> poison, double %277, i64 0
  %279 = shufflevector <2 x double> %278, <2 x double> poison, <2 x i32> zeroinitializer
  %280 = fmul <2 x double> %279, <double 1.500000e+00, double 1.500000e+00>
  %281 = fmul <2 x double> %279, <double 1.500000e+00, double 1.500000e+00>
  br label %282

282:                                              ; preds = %276, %282
  %283 = phi i64 [ %294, %282 ], [ 0, %276 ]
  %284 = getelementptr inbounds [1100 x double], ptr %5, i64 %258, i64 %283
  %285 = load <2 x double>, ptr %284, align 8, !tbaa !5, !alias.scope !22
  %286 = getelementptr inbounds double, ptr %284, i64 2
  %287 = load <2 x double>, ptr %286, align 8, !tbaa !5, !alias.scope !22
  %288 = getelementptr inbounds [1100 x double], ptr %3, i64 %199, i64 %283
  %289 = load <2 x double>, ptr %288, align 8, !tbaa !5, !alias.scope !24, !noalias !26
  %290 = getelementptr inbounds double, ptr %288, i64 2
  %291 = load <2 x double>, ptr %290, align 8, !tbaa !5, !alias.scope !24, !noalias !26
  %292 = tail call <2 x double> @llvm.fmuladd.v2f64(<2 x double> %280, <2 x double> %285, <2 x double> %289)
  %293 = tail call <2 x double> @llvm.fmuladd.v2f64(<2 x double> %281, <2 x double> %287, <2 x double> %291)
  store <2 x double> %292, ptr %288, align 8, !tbaa !5, !alias.scope !24, !noalias !26
  store <2 x double> %293, ptr %290, align 8, !tbaa !5, !alias.scope !24, !noalias !26
  %294 = add nuw i64 %283, 4
  %295 = icmp eq i64 %294, 1100
  br i1 %295, label %315, label %282, !llvm.loop !27

296:                                              ; preds = %257, %296
  %297 = phi i64 [ %313, %296 ], [ 0, %257 ]
  %298 = load double, ptr %259, align 8, !tbaa !5
  %299 = fmul double %298, 1.500000e+00
  %300 = getelementptr inbounds [1100 x double], ptr %5, i64 %258, i64 %297
  %301 = load double, ptr %300, align 8, !tbaa !5
  %302 = getelementptr inbounds [1100 x double], ptr %3, i64 %199, i64 %297
  %303 = load double, ptr %302, align 8, !tbaa !5
  %304 = tail call double @llvm.fmuladd.f64(double %299, double %301, double %303)
  store double %304, ptr %302, align 8, !tbaa !5
  %305 = or i64 %297, 1
  %306 = load double, ptr %259, align 8, !tbaa !5
  %307 = fmul double %306, 1.500000e+00
  %308 = getelementptr inbounds [1100 x double], ptr %5, i64 %258, i64 %305
  %309 = load double, ptr %308, align 8, !tbaa !5
  %310 = getelementptr inbounds [1100 x double], ptr %3, i64 %199, i64 %305
  %311 = load double, ptr %310, align 8, !tbaa !5
  %312 = tail call double @llvm.fmuladd.f64(double %307, double %309, double %311)
  store double %312, ptr %310, align 8, !tbaa !5
  %313 = add nuw nsw i64 %297, 2
  %314 = icmp eq i64 %313, 1100
  br i1 %314, label %315, label %296, !llvm.loop !28

315:                                              ; preds = %282, %296
  %316 = add nuw nsw i64 %258, 1
  %317 = icmp eq i64 %316, 1200
  br i1 %317, label %318, label %257, !llvm.loop !29

318:                                              ; preds = %315
  %319 = add nuw nsw i64 %199, 1
  %320 = icmp eq i64 %319, 1000
  br i1 %320, label %321, label %198, !llvm.loop !30

321:                                              ; preds = %318
  tail call void (...) @polybench_timer_stop() #7
  tail call void (...) @polybench_timer_print() #7
  %322 = icmp sgt i32 %0, 42
  br i1 %322, label %323, label %359

323:                                              ; preds = %321
  %324 = load ptr, ptr %1, align 8, !tbaa !31
  %325 = load i8, ptr %324, align 1
  %326 = icmp eq i8 %325, 0
  br i1 %326, label %327, label %359

327:                                              ; preds = %323
  %328 = load ptr, ptr @stderr, align 8, !tbaa !31
  %329 = tail call i64 @fwrite(ptr nonnull @.str.1, i64 22, i64 1, ptr %328) #8
  %330 = load ptr, ptr @stderr, align 8, !tbaa !31
  %331 = tail call i32 (ptr, ptr, ...) @fprintf(ptr noundef %330, ptr noundef nonnull @.str.2, ptr noundef nonnull @.str.3) #8
  br label %332

332:                                              ; preds = %351, %327
  %333 = phi i64 [ 0, %327 ], [ %352, %351 ]
  %334 = mul nuw nsw i64 %333, 1000
  br label %335

335:                                              ; preds = %344, %332
  %336 = phi i64 [ 0, %332 ], [ %349, %344 ]
  %337 = add nuw nsw i64 %336, %334
  %338 = trunc i64 %337 to i32
  %339 = urem i32 %338, 20
  %340 = icmp eq i32 %339, 0
  br i1 %340, label %341, label %344

341:                                              ; preds = %335
  %342 = load ptr, ptr @stderr, align 8, !tbaa !31
  %343 = tail call i32 @fputc(i32 10, ptr %342)
  br label %344

344:                                              ; preds = %341, %335
  %345 = load ptr, ptr @stderr, align 8, !tbaa !31
  %346 = getelementptr inbounds [1100 x double], ptr %3, i64 %333, i64 %336
  %347 = load double, ptr %346, align 8, !tbaa !5
  %348 = tail call i32 (ptr, ptr, ...) @fprintf(ptr noundef %345, ptr noundef nonnull @.str.5, double noundef %347) #8
  %349 = add nuw nsw i64 %336, 1
  %350 = icmp eq i64 %349, 1100
  br i1 %350, label %351, label %335, !llvm.loop !33

351:                                              ; preds = %344
  %352 = add nuw nsw i64 %333, 1
  %353 = icmp eq i64 %352, 1000
  br i1 %353, label %354, label %332, !llvm.loop !34

354:                                              ; preds = %351
  %355 = load ptr, ptr @stderr, align 8, !tbaa !31
  %356 = tail call i32 (ptr, ptr, ...) @fprintf(ptr noundef %355, ptr noundef nonnull @.str.6, ptr noundef nonnull @.str.3) #8
  %357 = load ptr, ptr @stderr, align 8, !tbaa !31
  %358 = tail call i64 @fwrite(ptr nonnull @.str.7, i64 22, i64 1, ptr %357) #8
  br label %359

359:                                              ; preds = %354, %323, %321
  tail call void @free(ptr noundef nonnull %3) #7
  tail call void @free(ptr noundef %4) #7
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
!13 = distinct !{!13, !10}
!14 = distinct !{!14, !10, !11, !12}
!15 = distinct !{!15, !10}
!16 = distinct !{!16, !10, !11, !12}
!17 = distinct !{!17, !10}
!18 = distinct !{!18, !10, !11, !12}
!19 = !{!20}
!20 = distinct !{!20, !21}
!21 = distinct !{!21, !"LVerDomain"}
!22 = !{!23}
!23 = distinct !{!23, !21}
!24 = !{!25}
!25 = distinct !{!25, !21}
!26 = !{!20, !23}
!27 = distinct !{!27, !10, !11, !12}
!28 = distinct !{!28, !10, !11}
!29 = distinct !{!29, !10}
!30 = distinct !{!30, !10}
!31 = !{!32, !32, i64 0}
!32 = !{!"any pointer", !7, i64 0}
!33 = distinct !{!33, !10}
!34 = distinct !{!34, !10}
