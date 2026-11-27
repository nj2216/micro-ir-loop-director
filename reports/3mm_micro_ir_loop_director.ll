; ModuleID = '/home/jeevan/polybench/polybench-c-4.2.1-beta/linear-algebra/kernels/3mm/3mm.c'
source_filename = "/home/jeevan/polybench/polybench-c-4.2.1-beta/linear-algebra/kernels/3mm/3mm.c"
target datalayout = "e-m:e-p270:32:32-p271:32:32-p272:64:64-i64:64-f80:128-n8:16:32:64-S128"
target triple = "x86_64-conda-linux-gnu"

@stderr = external local_unnamed_addr global ptr, align 8
@.str.1 = private unnamed_addr constant [23 x i8] c"==BEGIN DUMP_ARRAYS==\0A\00", align 1
@.str.2 = private unnamed_addr constant [15 x i8] c"begin dump: %s\00", align 1
@.str.3 = private unnamed_addr constant [2 x i8] c"G\00", align 1
@.str.5 = private unnamed_addr constant [8 x i8] c"%0.2lf \00", align 1
@.str.6 = private unnamed_addr constant [17 x i8] c"\0Aend   dump: %s\0A\00", align 1
@.str.7 = private unnamed_addr constant [23 x i8] c"==END   DUMP_ARRAYS==\0A\00", align 1

; Function Attrs: nounwind uwtable
define dso_local i32 @main(i32 noundef %0, ptr nocapture noundef readonly %1) local_unnamed_addr #0 {
  %3 = tail call ptr @polybench_alloc_data(i64 noundef 720000, i32 noundef 8) #6
  %4 = tail call ptr @polybench_alloc_data(i64 noundef 800000, i32 noundef 8) #6
  %5 = tail call ptr @polybench_alloc_data(i64 noundef 900000, i32 noundef 8) #6
  %6 = tail call ptr @polybench_alloc_data(i64 noundef 990000, i32 noundef 8) #6
  %7 = tail call ptr @polybench_alloc_data(i64 noundef 1080000, i32 noundef 8) #6
  %8 = tail call ptr @polybench_alloc_data(i64 noundef 1320000, i32 noundef 8) #6
  %9 = tail call ptr @polybench_alloc_data(i64 noundef 880000, i32 noundef 8) #6
  %10 = getelementptr double, ptr %4, i64 -3
  br label %11

11:                                               ; preds = %2, %56
  %12 = phi i64 [ 0, %2 ], [ %57, %56 ]
  %13 = insertelement <2 x i64> poison, i64 %12, i64 0
  %14 = shufflevector <2 x i64> %13, <2 x i64> poison, <2 x i32> zeroinitializer
  br label %15

15:                                               ; preds = %15, %11
  %16 = phi i64 [ 0, %11 ], [ %53, %15 ]
  %17 = phi <2 x i64> [ <i64 0, i64 4>, %11 ], [ %54, %15 ]
  %18 = shl i64 %16, 2
  %19 = mul nuw nsw <2 x i64> %17, %14
  %20 = trunc <2 x i64> %19 to <2 x i32>
  %21 = or <2 x i32> %20, <i32 1, i32 1>
  %22 = urem <2 x i32> %21, <i32 800, i32 800>
  %23 = sitofp <2 x i32> %22 to <2 x double>
  %24 = fdiv <2 x double> %23, <double 4.000000e+03, double 4.000000e+03>
  %25 = insertelement <2 x i64> poison, i64 %18, i64 0
  %26 = shufflevector <2 x i64> %25, <2 x i64> poison, <2 x i32> zeroinitializer
  %27 = or <2 x i64> %26, <i64 1, i64 5>
  %28 = mul nuw nsw <2 x i64> %27, %14
  %29 = trunc <2 x i64> %28 to <2 x i32>
  %30 = add <2 x i32> %29, <i32 1, i32 1>
  %31 = urem <2 x i32> %30, <i32 800, i32 800>
  %32 = sitofp <2 x i32> %31 to <2 x double>
  %33 = fdiv <2 x double> %32, <double 4.000000e+03, double 4.000000e+03>
  %34 = or <2 x i64> %26, <i64 2, i64 6>
  %35 = mul nuw nsw <2 x i64> %34, %14
  %36 = trunc <2 x i64> %35 to <2 x i32>
  %37 = or <2 x i32> %36, <i32 1, i32 1>
  %38 = urem <2 x i32> %37, <i32 800, i32 800>
  %39 = sitofp <2 x i32> %38 to <2 x double>
  %40 = fdiv <2 x double> %39, <double 4.000000e+03, double 4.000000e+03>
  %41 = or <2 x i64> %26, <i64 3, i64 7>
  %42 = mul nuw nsw <2 x i64> %41, %14
  %43 = trunc <2 x i64> %42 to <2 x i32>
  %44 = add <2 x i32> %43, <i32 1, i32 1>
  %45 = urem <2 x i32> %44, <i32 800, i32 800>
  %46 = sitofp <2 x i32> %45 to <2 x double>
  %47 = fdiv <2 x double> %46, <double 4.000000e+03, double 4.000000e+03>
  %48 = extractelement <2 x i64> %41, i64 0
  %49 = getelementptr [1000 x double], ptr %10, i64 %12, i64 %48
  %50 = shufflevector <2 x double> %24, <2 x double> %33, <4 x i32> <i32 0, i32 1, i32 2, i32 3>
  %51 = shufflevector <2 x double> %40, <2 x double> %47, <4 x i32> <i32 0, i32 1, i32 2, i32 3>
  %52 = shufflevector <4 x double> %50, <4 x double> %51, <8 x i32> <i32 0, i32 2, i32 4, i32 6, i32 1, i32 3, i32 5, i32 7>
  store <8 x double> %52, ptr %49, align 8, !tbaa !5
  %53 = add nuw i64 %16, 2
  %54 = add <2 x i64> %17, <i64 8, i64 8>
  %55 = icmp eq i64 %53, 250
  br i1 %55, label %56, label %15, !llvm.loop !9

56:                                               ; preds = %15
  %57 = add nuw nsw i64 %12, 1
  %58 = icmp eq i64 %57, 800
  br i1 %58, label %59, label %11, !llvm.loop !13

59:                                               ; preds = %56
  %60 = getelementptr double, ptr %5, i64 -3
  br label %61

61:                                               ; preds = %59, %107
  %62 = phi i64 [ %136, %107 ], [ 0, %59 ]
  %63 = insertelement <2 x i64> poison, i64 %62, i64 0
  %64 = shufflevector <2 x i64> %63, <2 x i64> poison, <2 x i32> zeroinitializer
  br label %65

65:                                               ; preds = %65, %61
  %66 = phi i64 [ 0, %61 ], [ %104, %65 ]
  %67 = phi <2 x i64> [ <i64 0, i64 4>, %61 ], [ %105, %65 ]
  %68 = shl i64 %66, 2
  %69 = insertelement <2 x i64> poison, i64 %68, i64 0
  %70 = shufflevector <2 x i64> %69, <2 x i64> poison, <2 x i32> zeroinitializer
  %71 = or <2 x i64> %70, <i64 1, i64 5>
  %72 = mul nuw nsw <2 x i64> %71, %64
  %73 = trunc <2 x i64> %72 to <2 x i32>
  %74 = add <2 x i32> %73, <i32 2, i32 2>
  %75 = urem <2 x i32> %74, <i32 900, i32 900>
  %76 = sitofp <2 x i32> %75 to <2 x double>
  %77 = fdiv <2 x double> %76, <double 4.500000e+03, double 4.500000e+03>
  %78 = or <2 x i64> %70, <i64 2, i64 6>
  %79 = mul nuw nsw <2 x i64> %78, %64
  %80 = trunc <2 x i64> %79 to <2 x i32>
  %81 = add <2 x i32> %80, <i32 2, i32 2>
  %82 = urem <2 x i32> %81, <i32 900, i32 900>
  %83 = sitofp <2 x i32> %82 to <2 x double>
  %84 = fdiv <2 x double> %83, <double 4.500000e+03, double 4.500000e+03>
  %85 = or <2 x i64> %70, <i64 3, i64 7>
  %86 = mul nuw nsw <2 x i64> %85, %64
  %87 = trunc <2 x i64> %86 to <2 x i32>
  %88 = add <2 x i32> %87, <i32 2, i32 2>
  %89 = urem <2 x i32> %88, <i32 900, i32 900>
  %90 = sitofp <2 x i32> %89 to <2 x double>
  %91 = fdiv <2 x double> %90, <double 4.500000e+03, double 4.500000e+03>
  %92 = add nuw nsw <2 x i64> %67, <i64 4, i64 4>
  %93 = mul nuw nsw <2 x i64> %92, %64
  %94 = trunc <2 x i64> %93 to <2 x i32>
  %95 = or <2 x i32> %94, <i32 2, i32 2>
  %96 = urem <2 x i32> %95, <i32 900, i32 900>
  %97 = sitofp <2 x i32> %96 to <2 x double>
  %98 = fdiv <2 x double> %97, <double 4.500000e+03, double 4.500000e+03>
  %99 = extractelement <2 x i64> %85, i64 0
  %100 = getelementptr [900 x double], ptr %60, i64 %62, i64 %99
  %101 = shufflevector <2 x double> %77, <2 x double> %84, <4 x i32> <i32 0, i32 1, i32 2, i32 3>
  %102 = shufflevector <2 x double> %91, <2 x double> %98, <4 x i32> <i32 0, i32 1, i32 2, i32 3>
  %103 = shufflevector <4 x double> %101, <4 x double> %102, <8 x i32> <i32 0, i32 2, i32 4, i32 6, i32 1, i32 3, i32 5, i32 7>
  store <8 x double> %103, ptr %100, align 8, !tbaa !5
  %104 = add nuw i64 %66, 2
  %105 = add <2 x i64> %67, <i64 8, i64 8>
  %106 = icmp eq i64 %104, 224
  br i1 %106, label %107, label %65, !llvm.loop !14

107:                                              ; preds = %65
  %108 = trunc i64 %62 to i32
  %109 = mul i32 %108, 897
  %110 = add i32 %109, 2
  %111 = urem i32 %110, 900
  %112 = sitofp i32 %111 to double
  %113 = fdiv double %112, 4.500000e+03
  %114 = getelementptr inbounds [900 x double], ptr %5, i64 %62, i64 896
  store double %113, ptr %114, align 8, !tbaa !5
  %115 = trunc i64 %62 to i32
  %116 = mul i32 %115, 898
  %117 = add i32 %116, 2
  %118 = urem i32 %117, 900
  %119 = sitofp i32 %118 to double
  %120 = fdiv double %119, 4.500000e+03
  %121 = getelementptr inbounds [900 x double], ptr %5, i64 %62, i64 897
  store double %120, ptr %121, align 8, !tbaa !5
  %122 = trunc i64 %62 to i32
  %123 = mul i32 %122, 899
  %124 = add i32 %123, 2
  %125 = urem i32 %124, 900
  %126 = sitofp i32 %125 to double
  %127 = fdiv double %126, 4.500000e+03
  %128 = getelementptr inbounds [900 x double], ptr %5, i64 %62, i64 898
  store double %127, ptr %128, align 8, !tbaa !5
  %129 = trunc i64 %62 to i32
  %130 = mul i32 %129, 900
  %131 = or i32 %130, 2
  %132 = urem i32 %131, 900
  %133 = sitofp i32 %132 to double
  %134 = fdiv double %133, 4.500000e+03
  %135 = getelementptr inbounds [900 x double], ptr %5, i64 %62, i64 899
  store double %134, ptr %135, align 8, !tbaa !5
  %136 = add nuw nsw i64 %62, 1
  %137 = icmp eq i64 %136, 1000
  br i1 %137, label %138, label %61, !llvm.loop !15

138:                                              ; preds = %107
  %139 = getelementptr double, ptr %7, i64 -3
  br label %140

140:                                              ; preds = %138, %182
  %141 = phi i64 [ %183, %182 ], [ 0, %138 ]
  %142 = insertelement <2 x i64> poison, i64 %141, i64 0
  %143 = shufflevector <2 x i64> %142, <2 x i64> poison, <2 x i32> zeroinitializer
  br label %144

144:                                              ; preds = %144, %140
  %145 = phi i64 [ 0, %140 ], [ %179, %144 ]
  %146 = phi <2 x i64> [ <i64 0, i64 4>, %140 ], [ %180, %144 ]
  %147 = shl i64 %145, 2
  %148 = insertelement <2 x i64> poison, i64 %147, i64 0
  %149 = shufflevector <2 x i64> %148, <2 x i64> poison, <2 x i32> zeroinitializer
  %150 = or <2 x i64> %149, <i64 3, i64 7>
  %151 = mul nuw nsw <2 x i64> %150, %143
  %152 = trunc <2 x i64> %151 to <2 x i32>
  %153 = urem <2 x i32> %152, <i32 1100, i32 1100>
  %154 = sitofp <2 x i32> %153 to <2 x double>
  %155 = fdiv <2 x double> %154, <double 5.500000e+03, double 5.500000e+03>
  %156 = add nuw nsw <2 x i64> %146, <i64 4, i64 4>
  %157 = mul nuw nsw <2 x i64> %156, %143
  %158 = trunc <2 x i64> %157 to <2 x i32>
  %159 = urem <2 x i32> %158, <i32 1100, i32 1100>
  %160 = sitofp <2 x i32> %159 to <2 x double>
  %161 = fdiv <2 x double> %160, <double 5.500000e+03, double 5.500000e+03>
  %162 = add nuw nsw <2 x i64> %146, <i64 5, i64 5>
  %163 = mul nuw nsw <2 x i64> %162, %143
  %164 = trunc <2 x i64> %163 to <2 x i32>
  %165 = urem <2 x i32> %164, <i32 1100, i32 1100>
  %166 = sitofp <2 x i32> %165 to <2 x double>
  %167 = fdiv <2 x double> %166, <double 5.500000e+03, double 5.500000e+03>
  %168 = add nuw nsw <2 x i64> %146, <i64 6, i64 6>
  %169 = mul nuw nsw <2 x i64> %168, %143
  %170 = trunc <2 x i64> %169 to <2 x i32>
  %171 = urem <2 x i32> %170, <i32 1100, i32 1100>
  %172 = sitofp <2 x i32> %171 to <2 x double>
  %173 = fdiv <2 x double> %172, <double 5.500000e+03, double 5.500000e+03>
  %174 = extractelement <2 x i64> %150, i64 0
  %175 = getelementptr [1200 x double], ptr %139, i64 %141, i64 %174
  %176 = shufflevector <2 x double> %155, <2 x double> %161, <4 x i32> <i32 0, i32 1, i32 2, i32 3>
  %177 = shufflevector <2 x double> %167, <2 x double> %173, <4 x i32> <i32 0, i32 1, i32 2, i32 3>
  %178 = shufflevector <4 x double> %176, <4 x double> %177, <8 x i32> <i32 0, i32 2, i32 4, i32 6, i32 1, i32 3, i32 5, i32 7>
  store <8 x double> %178, ptr %175, align 8, !tbaa !5
  %179 = add nuw i64 %145, 2
  %180 = add <2 x i64> %146, <i64 8, i64 8>
  %181 = icmp eq i64 %179, 300
  br i1 %181, label %182, label %144, !llvm.loop !16

182:                                              ; preds = %144
  %183 = add nuw nsw i64 %141, 1
  %184 = icmp eq i64 %183, 900
  br i1 %184, label %185, label %140, !llvm.loop !17

185:                                              ; preds = %182
  %186 = getelementptr double, ptr %8, i64 -3
  br label %187

187:                                              ; preds = %185, %233
  %188 = phi i64 [ %262, %233 ], [ 0, %185 ]
  %189 = insertelement <2 x i64> poison, i64 %188, i64 0
  %190 = shufflevector <2 x i64> %189, <2 x i64> poison, <2 x i32> zeroinitializer
  br label %191

191:                                              ; preds = %191, %187
  %192 = phi i64 [ 0, %187 ], [ %230, %191 ]
  %193 = phi <2 x i64> [ <i64 0, i64 4>, %187 ], [ %231, %191 ]
  %194 = shl i64 %192, 2
  %195 = insertelement <2 x i64> poison, i64 %194, i64 0
  %196 = shufflevector <2 x i64> %195, <2 x i64> poison, <2 x i32> zeroinitializer
  %197 = or <2 x i64> %196, <i64 2, i64 6>
  %198 = mul nuw nsw <2 x i64> %197, %190
  %199 = trunc <2 x i64> %198 to <2 x i32>
  %200 = add <2 x i32> %199, <i32 2, i32 2>
  %201 = urem <2 x i32> %200, <i32 1000, i32 1000>
  %202 = sitofp <2 x i32> %201 to <2 x double>
  %203 = fdiv <2 x double> %202, <double 5.000000e+03, double 5.000000e+03>
  %204 = or <2 x i64> %196, <i64 3, i64 7>
  %205 = mul nuw nsw <2 x i64> %204, %190
  %206 = trunc <2 x i64> %205 to <2 x i32>
  %207 = add <2 x i32> %206, <i32 2, i32 2>
  %208 = urem <2 x i32> %207, <i32 1000, i32 1000>
  %209 = sitofp <2 x i32> %208 to <2 x double>
  %210 = fdiv <2 x double> %209, <double 5.000000e+03, double 5.000000e+03>
  %211 = add nuw nsw <2 x i64> %193, <i64 4, i64 4>
  %212 = mul nuw nsw <2 x i64> %211, %190
  %213 = trunc <2 x i64> %212 to <2 x i32>
  %214 = or <2 x i32> %213, <i32 2, i32 2>
  %215 = urem <2 x i32> %214, <i32 1000, i32 1000>
  %216 = sitofp <2 x i32> %215 to <2 x double>
  %217 = fdiv <2 x double> %216, <double 5.000000e+03, double 5.000000e+03>
  %218 = add nuw nsw <2 x i64> %193, <i64 5, i64 5>
  %219 = mul nuw nsw <2 x i64> %218, %190
  %220 = trunc <2 x i64> %219 to <2 x i32>
  %221 = add <2 x i32> %220, <i32 2, i32 2>
  %222 = urem <2 x i32> %221, <i32 1000, i32 1000>
  %223 = sitofp <2 x i32> %222 to <2 x double>
  %224 = fdiv <2 x double> %223, <double 5.000000e+03, double 5.000000e+03>
  %225 = extractelement <2 x i64> %204, i64 0
  %226 = getelementptr [1100 x double], ptr %186, i64 %188, i64 %225
  %227 = shufflevector <2 x double> %203, <2 x double> %210, <4 x i32> <i32 0, i32 1, i32 2, i32 3>
  %228 = shufflevector <2 x double> %217, <2 x double> %224, <4 x i32> <i32 0, i32 1, i32 2, i32 3>
  %229 = shufflevector <4 x double> %227, <4 x double> %228, <8 x i32> <i32 0, i32 2, i32 4, i32 6, i32 1, i32 3, i32 5, i32 7>
  store <8 x double> %229, ptr %226, align 8, !tbaa !5
  %230 = add nuw i64 %192, 2
  %231 = add <2 x i64> %193, <i64 8, i64 8>
  %232 = icmp eq i64 %230, 274
  br i1 %232, label %233, label %191, !llvm.loop !18

233:                                              ; preds = %191
  %234 = trunc i64 %188 to i32
  %235 = mul i32 %234, 1098
  %236 = add i32 %235, 2
  %237 = urem i32 %236, 1000
  %238 = sitofp i32 %237 to double
  %239 = fdiv double %238, 5.000000e+03
  %240 = getelementptr inbounds [1100 x double], ptr %8, i64 %188, i64 1096
  store double %239, ptr %240, align 8, !tbaa !5
  %241 = trunc i64 %188 to i32
  %242 = mul i32 %241, 1099
  %243 = add i32 %242, 2
  %244 = urem i32 %243, 1000
  %245 = sitofp i32 %244 to double
  %246 = fdiv double %245, 5.000000e+03
  %247 = getelementptr inbounds [1100 x double], ptr %8, i64 %188, i64 1097
  store double %246, ptr %247, align 8, !tbaa !5
  %248 = trunc i64 %188 to i32
  %249 = mul i32 %248, 1100
  %250 = or i32 %249, 2
  %251 = urem i32 %250, 1000
  %252 = sitofp i32 %251 to double
  %253 = fdiv double %252, 5.000000e+03
  %254 = getelementptr inbounds [1100 x double], ptr %8, i64 %188, i64 1098
  store double %253, ptr %254, align 8, !tbaa !5
  %255 = trunc i64 %188 to i32
  %256 = mul i32 %255, 1101
  %257 = add i32 %256, 2
  %258 = urem i32 %257, 1000
  %259 = sitofp i32 %258 to double
  %260 = fdiv double %259, 5.000000e+03
  %261 = getelementptr inbounds [1100 x double], ptr %8, i64 %188, i64 1099
  store double %260, ptr %261, align 8, !tbaa !5
  %262 = add nuw nsw i64 %188, 1
  %263 = icmp eq i64 %262, 1200
  br i1 %263, label %264, label %187, !llvm.loop !19

264:                                              ; preds = %233
  tail call void (...) @polybench_timer_start() #6
  br label %265

265:                                              ; preds = %301, %264
  %266 = phi i64 [ 0, %264 ], [ %302, %301 ]
  br label %267

267:                                              ; preds = %298, %265
  %268 = phi i64 [ 0, %265 ], [ %299, %298 ]
  %269 = getelementptr inbounds [900 x double], ptr %3, i64 %266, i64 %268
  store double 0.000000e+00, ptr %269, align 8, !tbaa !5
  br label %270

270:                                              ; preds = %270, %267
  %271 = phi i64 [ 0, %267 ], [ %296, %270 ]
  %272 = phi double [ 0.000000e+00, %267 ], [ %295, %270 ]
  %273 = getelementptr inbounds [1000 x double], ptr %4, i64 %266, i64 %271
  %274 = load double, ptr %273, align 8, !tbaa !5
  %275 = getelementptr inbounds [900 x double], ptr %5, i64 %271, i64 %268
  %276 = load double, ptr %275, align 8, !tbaa !5
  %277 = tail call double @llvm.fmuladd.f64(double %274, double %276, double %272)
  store double %277, ptr %269, align 8, !tbaa !5
  %278 = or i64 %271, 1
  %279 = getelementptr inbounds [1000 x double], ptr %4, i64 %266, i64 %278
  %280 = load double, ptr %279, align 8, !tbaa !5
  %281 = getelementptr inbounds [900 x double], ptr %5, i64 %278, i64 %268
  %282 = load double, ptr %281, align 8, !tbaa !5
  %283 = tail call double @llvm.fmuladd.f64(double %280, double %282, double %277)
  store double %283, ptr %269, align 8, !tbaa !5
  %284 = or i64 %271, 2
  %285 = getelementptr inbounds [1000 x double], ptr %4, i64 %266, i64 %284
  %286 = load double, ptr %285, align 8, !tbaa !5
  %287 = getelementptr inbounds [900 x double], ptr %5, i64 %284, i64 %268
  %288 = load double, ptr %287, align 8, !tbaa !5
  %289 = tail call double @llvm.fmuladd.f64(double %286, double %288, double %283)
  store double %289, ptr %269, align 8, !tbaa !5
  %290 = or i64 %271, 3
  %291 = getelementptr inbounds [1000 x double], ptr %4, i64 %266, i64 %290
  %292 = load double, ptr %291, align 8, !tbaa !5
  %293 = getelementptr inbounds [900 x double], ptr %5, i64 %290, i64 %268
  %294 = load double, ptr %293, align 8, !tbaa !5
  %295 = tail call double @llvm.fmuladd.f64(double %292, double %294, double %289)
  store double %295, ptr %269, align 8, !tbaa !5
  %296 = add nuw nsw i64 %271, 4
  %297 = icmp ult i64 %271, 996
  br i1 %297, label %270, label %298, !llvm.loop !20

298:                                              ; preds = %270
  %299 = add nuw nsw i64 %268, 1
  %300 = icmp eq i64 %299, 900
  br i1 %300, label %301, label %267, !llvm.loop !21

301:                                              ; preds = %298
  %302 = add nuw nsw i64 %266, 1
  %303 = icmp eq i64 %302, 800
  br i1 %303, label %304, label %265, !llvm.loop !22

304:                                              ; preds = %301, %340
  %305 = phi i64 [ %341, %340 ], [ 0, %301 ]
  br label %306

306:                                              ; preds = %337, %304
  %307 = phi i64 [ 0, %304 ], [ %338, %337 ]
  %308 = getelementptr inbounds [1100 x double], ptr %6, i64 %305, i64 %307
  store double 0.000000e+00, ptr %308, align 8, !tbaa !5
  br label %309

309:                                              ; preds = %309, %306
  %310 = phi i64 [ 0, %306 ], [ %335, %309 ]
  %311 = phi double [ 0.000000e+00, %306 ], [ %334, %309 ]
  %312 = getelementptr inbounds [1200 x double], ptr %7, i64 %305, i64 %310
  %313 = load double, ptr %312, align 8, !tbaa !5
  %314 = getelementptr inbounds [1100 x double], ptr %8, i64 %310, i64 %307
  %315 = load double, ptr %314, align 8, !tbaa !5
  %316 = tail call double @llvm.fmuladd.f64(double %313, double %315, double %311)
  store double %316, ptr %308, align 8, !tbaa !5
  %317 = or i64 %310, 1
  %318 = getelementptr inbounds [1200 x double], ptr %7, i64 %305, i64 %317
  %319 = load double, ptr %318, align 8, !tbaa !5
  %320 = getelementptr inbounds [1100 x double], ptr %8, i64 %317, i64 %307
  %321 = load double, ptr %320, align 8, !tbaa !5
  %322 = tail call double @llvm.fmuladd.f64(double %319, double %321, double %316)
  store double %322, ptr %308, align 8, !tbaa !5
  %323 = or i64 %310, 2
  %324 = getelementptr inbounds [1200 x double], ptr %7, i64 %305, i64 %323
  %325 = load double, ptr %324, align 8, !tbaa !5
  %326 = getelementptr inbounds [1100 x double], ptr %8, i64 %323, i64 %307
  %327 = load double, ptr %326, align 8, !tbaa !5
  %328 = tail call double @llvm.fmuladd.f64(double %325, double %327, double %322)
  store double %328, ptr %308, align 8, !tbaa !5
  %329 = or i64 %310, 3
  %330 = getelementptr inbounds [1200 x double], ptr %7, i64 %305, i64 %329
  %331 = load double, ptr %330, align 8, !tbaa !5
  %332 = getelementptr inbounds [1100 x double], ptr %8, i64 %329, i64 %307
  %333 = load double, ptr %332, align 8, !tbaa !5
  %334 = tail call double @llvm.fmuladd.f64(double %331, double %333, double %328)
  store double %334, ptr %308, align 8, !tbaa !5
  %335 = add nuw nsw i64 %310, 4
  %336 = icmp ult i64 %310, 1196
  br i1 %336, label %309, label %337, !llvm.loop !23

337:                                              ; preds = %309
  %338 = add nuw nsw i64 %307, 1
  %339 = icmp eq i64 %338, 1100
  br i1 %339, label %340, label %306, !llvm.loop !24

340:                                              ; preds = %337
  %341 = add nuw nsw i64 %305, 1
  %342 = icmp eq i64 %341, 900
  br i1 %342, label %343, label %304, !llvm.loop !25

343:                                              ; preds = %340, %379
  %344 = phi i64 [ %380, %379 ], [ 0, %340 ]
  br label %345

345:                                              ; preds = %376, %343
  %346 = phi i64 [ 0, %343 ], [ %377, %376 ]
  %347 = getelementptr inbounds [1100 x double], ptr %9, i64 %344, i64 %346
  store double 0.000000e+00, ptr %347, align 8, !tbaa !5
  br label %348

348:                                              ; preds = %348, %345
  %349 = phi i64 [ 0, %345 ], [ %374, %348 ]
  %350 = phi double [ 0.000000e+00, %345 ], [ %373, %348 ]
  %351 = getelementptr inbounds [900 x double], ptr %3, i64 %344, i64 %349
  %352 = load double, ptr %351, align 8, !tbaa !5
  %353 = getelementptr inbounds [1100 x double], ptr %6, i64 %349, i64 %346
  %354 = load double, ptr %353, align 8, !tbaa !5
  %355 = tail call double @llvm.fmuladd.f64(double %352, double %354, double %350)
  store double %355, ptr %347, align 8, !tbaa !5
  %356 = or i64 %349, 1
  %357 = getelementptr inbounds [900 x double], ptr %3, i64 %344, i64 %356
  %358 = load double, ptr %357, align 8, !tbaa !5
  %359 = getelementptr inbounds [1100 x double], ptr %6, i64 %356, i64 %346
  %360 = load double, ptr %359, align 8, !tbaa !5
  %361 = tail call double @llvm.fmuladd.f64(double %358, double %360, double %355)
  store double %361, ptr %347, align 8, !tbaa !5
  %362 = or i64 %349, 2
  %363 = getelementptr inbounds [900 x double], ptr %3, i64 %344, i64 %362
  %364 = load double, ptr %363, align 8, !tbaa !5
  %365 = getelementptr inbounds [1100 x double], ptr %6, i64 %362, i64 %346
  %366 = load double, ptr %365, align 8, !tbaa !5
  %367 = tail call double @llvm.fmuladd.f64(double %364, double %366, double %361)
  store double %367, ptr %347, align 8, !tbaa !5
  %368 = or i64 %349, 3
  %369 = getelementptr inbounds [900 x double], ptr %3, i64 %344, i64 %368
  %370 = load double, ptr %369, align 8, !tbaa !5
  %371 = getelementptr inbounds [1100 x double], ptr %6, i64 %368, i64 %346
  %372 = load double, ptr %371, align 8, !tbaa !5
  %373 = tail call double @llvm.fmuladd.f64(double %370, double %372, double %367)
  store double %373, ptr %347, align 8, !tbaa !5
  %374 = add nuw nsw i64 %349, 4
  %375 = icmp ult i64 %349, 896
  br i1 %375, label %348, label %376, !llvm.loop !26

376:                                              ; preds = %348
  %377 = add nuw nsw i64 %346, 1
  %378 = icmp eq i64 %377, 1100
  br i1 %378, label %379, label %345, !llvm.loop !27

379:                                              ; preds = %376
  %380 = add nuw nsw i64 %344, 1
  %381 = icmp eq i64 %380, 800
  br i1 %381, label %382, label %343, !llvm.loop !28

382:                                              ; preds = %379
  tail call void (...) @polybench_timer_stop() #6
  tail call void (...) @polybench_timer_print() #6
  %383 = icmp sgt i32 %0, 42
  br i1 %383, label %384, label %420

384:                                              ; preds = %382
  %385 = load ptr, ptr %1, align 8, !tbaa !29
  %386 = load i8, ptr %385, align 1
  %387 = icmp eq i8 %386, 0
  br i1 %387, label %388, label %420

388:                                              ; preds = %384
  %389 = load ptr, ptr @stderr, align 8, !tbaa !29
  %390 = tail call i64 @fwrite(ptr nonnull @.str.1, i64 22, i64 1, ptr %389) #7
  %391 = load ptr, ptr @stderr, align 8, !tbaa !29
  %392 = tail call i32 (ptr, ptr, ...) @fprintf(ptr noundef %391, ptr noundef nonnull @.str.2, ptr noundef nonnull @.str.3) #7
  br label %393

393:                                              ; preds = %412, %388
  %394 = phi i64 [ 0, %388 ], [ %413, %412 ]
  %395 = mul nuw nsw i64 %394, 800
  br label %396

396:                                              ; preds = %405, %393
  %397 = phi i64 [ 0, %393 ], [ %410, %405 ]
  %398 = add nuw nsw i64 %397, %395
  %399 = trunc i64 %398 to i32
  %400 = urem i32 %399, 20
  %401 = icmp eq i32 %400, 0
  br i1 %401, label %402, label %405

402:                                              ; preds = %396
  %403 = load ptr, ptr @stderr, align 8, !tbaa !29
  %404 = tail call i32 @fputc(i32 10, ptr %403)
  br label %405

405:                                              ; preds = %402, %396
  %406 = load ptr, ptr @stderr, align 8, !tbaa !29
  %407 = getelementptr inbounds [1100 x double], ptr %9, i64 %394, i64 %397
  %408 = load double, ptr %407, align 8, !tbaa !5
  %409 = tail call i32 (ptr, ptr, ...) @fprintf(ptr noundef %406, ptr noundef nonnull @.str.5, double noundef %408) #7
  %410 = add nuw nsw i64 %397, 1
  %411 = icmp eq i64 %410, 1100
  br i1 %411, label %412, label %396, !llvm.loop !31

412:                                              ; preds = %405
  %413 = add nuw nsw i64 %394, 1
  %414 = icmp eq i64 %413, 800
  br i1 %414, label %415, label %393, !llvm.loop !32

415:                                              ; preds = %412
  %416 = load ptr, ptr @stderr, align 8, !tbaa !29
  %417 = tail call i32 (ptr, ptr, ...) @fprintf(ptr noundef %416, ptr noundef nonnull @.str.6, ptr noundef nonnull @.str.3) #7
  %418 = load ptr, ptr @stderr, align 8, !tbaa !29
  %419 = tail call i64 @fwrite(ptr nonnull @.str.7, i64 22, i64 1, ptr %418) #7
  br label %420

420:                                              ; preds = %415, %384, %382
  tail call void @free(ptr noundef %3) #6
  tail call void @free(ptr noundef %4) #6
  tail call void @free(ptr noundef %5) #6
  tail call void @free(ptr noundef %6) #6
  tail call void @free(ptr noundef %7) #6
  tail call void @free(ptr noundef %8) #6
  tail call void @free(ptr noundef nonnull %9) #6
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
!26 = distinct !{!26, !10}
!27 = distinct !{!27, !10}
!28 = distinct !{!28, !10}
!29 = !{!30, !30, i64 0}
!30 = !{!"any pointer", !7, i64 0}
!31 = distinct !{!31, !10}
!32 = distinct !{!32, !10}
