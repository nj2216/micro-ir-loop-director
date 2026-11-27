; ModuleID = '/home/jeevan/polybench/polybench-c-4.2.1-beta/linear-algebra/kernels/atax/atax.c'
source_filename = "/home/jeevan/polybench/polybench-c-4.2.1-beta/linear-algebra/kernels/atax/atax.c"
target datalayout = "e-m:e-p270:32:32-p271:32:32-p272:64:64-i64:64-f80:128-n8:16:32:64-S128"
target triple = "x86_64-conda-linux-gnu"

@stderr = external local_unnamed_addr global ptr, align 8
@.str.1 = private unnamed_addr constant [23 x i8] c"==BEGIN DUMP_ARRAYS==\0A\00", align 1
@.str.2 = private unnamed_addr constant [15 x i8] c"begin dump: %s\00", align 1
@.str.3 = private unnamed_addr constant [2 x i8] c"y\00", align 1
@.str.5 = private unnamed_addr constant [8 x i8] c"%0.2lf \00", align 1
@.str.6 = private unnamed_addr constant [17 x i8] c"\0Aend   dump: %s\0A\00", align 1
@.str.7 = private unnamed_addr constant [23 x i8] c"==END   DUMP_ARRAYS==\0A\00", align 1

; Function Attrs: nounwind uwtable
define dso_local i32 @main(i32 noundef %0, ptr nocapture noundef readonly %1) local_unnamed_addr #0 {
  %3 = tail call ptr @polybench_alloc_data(i64 noundef 3990000, i32 noundef 8) #8
  %4 = tail call ptr @polybench_alloc_data(i64 noundef 2100, i32 noundef 8) #8
  %5 = tail call ptr @polybench_alloc_data(i64 noundef 2100, i32 noundef 8) #8
  %6 = tail call ptr @polybench_alloc_data(i64 noundef 1900, i32 noundef 8) #8
  %7 = getelementptr double, ptr %4, i64 -3
  br label %8

8:                                                ; preds = %8, %2
  %9 = phi i64 [ 0, %2 ], [ %37, %8 ]
  %10 = phi <2 x i32> [ <i32 0, i32 4>, %2 ], [ %38, %8 ]
  %11 = shl i64 %9, 2
  %12 = sitofp <2 x i32> %10 to <2 x double>
  %13 = fdiv <2 x double> %12, <double 2.100000e+03, double 2.100000e+03>
  %14 = fadd <2 x double> %13, <double 1.000000e+00, double 1.000000e+00>
  %15 = insertelement <2 x i64> poison, i64 %11, i64 0
  %16 = shufflevector <2 x i64> %15, <2 x i64> poison, <2 x i32> zeroinitializer
  %17 = trunc <2 x i64> %16 to <2 x i32>
  %18 = or <2 x i32> %17, <i32 1, i32 5>
  %19 = sitofp <2 x i32> %18 to <2 x double>
  %20 = fdiv <2 x double> %19, <double 2.100000e+03, double 2.100000e+03>
  %21 = fadd <2 x double> %20, <double 1.000000e+00, double 1.000000e+00>
  %22 = trunc <2 x i64> %16 to <2 x i32>
  %23 = or <2 x i32> %22, <i32 2, i32 6>
  %24 = sitofp <2 x i32> %23 to <2 x double>
  %25 = fdiv <2 x double> %24, <double 2.100000e+03, double 2.100000e+03>
  %26 = fadd <2 x double> %25, <double 1.000000e+00, double 1.000000e+00>
  %27 = or <2 x i64> %16, <i64 3, i64 7>
  %28 = trunc <2 x i64> %27 to <2 x i32>
  %29 = sitofp <2 x i32> %28 to <2 x double>
  %30 = fdiv <2 x double> %29, <double 2.100000e+03, double 2.100000e+03>
  %31 = fadd <2 x double> %30, <double 1.000000e+00, double 1.000000e+00>
  %32 = extractelement <2 x i64> %27, i64 0
  %33 = getelementptr double, ptr %7, i64 %32
  %34 = shufflevector <2 x double> %14, <2 x double> %21, <4 x i32> <i32 0, i32 1, i32 2, i32 3>
  %35 = shufflevector <2 x double> %26, <2 x double> %31, <4 x i32> <i32 0, i32 1, i32 2, i32 3>
  %36 = shufflevector <4 x double> %34, <4 x double> %35, <8 x i32> <i32 0, i32 2, i32 4, i32 6, i32 1, i32 3, i32 5, i32 7>
  store <8 x double> %36, ptr %33, align 8, !tbaa !5
  %37 = add nuw i64 %9, 2
  %38 = add <2 x i32> %10, <i32 8, i32 8>
  %39 = icmp eq i64 %37, 524
  br i1 %39, label %40, label %8, !llvm.loop !9

40:                                               ; preds = %8
  %41 = getelementptr inbounds double, ptr %4, i64 2096
  store <2 x double> <double 0x3FFFF832B65E991D, double 0x3FFFFA2608C6F2D6>, ptr %41, align 8, !tbaa !5
  %42 = getelementptr inbounds double, ptr %4, i64 2098
  store <2 x double> <double 0x3FFFFC195B2F4C8E, double 0x3FFFFE0CAD97A647>, ptr %42, align 8, !tbaa !5
  %43 = getelementptr double, ptr %3, i64 -3
  br label %44

44:                                               ; preds = %40, %85
  %45 = phi i64 [ %100, %85 ], [ 0, %40 ]
  %46 = insertelement <2 x i64> poison, i64 %45, i64 0
  %47 = shufflevector <2 x i64> %46, <2 x i64> poison, <2 x i32> zeroinitializer
  br label %48

48:                                               ; preds = %48, %44
  %49 = phi i64 [ 0, %44 ], [ %82, %48 ]
  %50 = phi <2 x i64> [ <i64 0, i64 4>, %44 ], [ %83, %48 ]
  %51 = shl i64 %49, 2
  %52 = add nuw nsw <2 x i64> %50, %47
  %53 = trunc <2 x i64> %52 to <2 x i32>
  %54 = urem <2 x i32> %53, <i32 2100, i32 2100>
  %55 = sitofp <2 x i32> %54 to <2 x double>
  %56 = fdiv <2 x double> %55, <double 9.500000e+03, double 9.500000e+03>
  %57 = insertelement <2 x i64> poison, i64 %51, i64 0
  %58 = shufflevector <2 x i64> %57, <2 x i64> poison, <2 x i32> zeroinitializer
  %59 = or <2 x i64> %58, <i64 1, i64 5>
  %60 = add nuw nsw <2 x i64> %59, %47
  %61 = trunc <2 x i64> %60 to <2 x i32>
  %62 = urem <2 x i32> %61, <i32 2100, i32 2100>
  %63 = sitofp <2 x i32> %62 to <2 x double>
  %64 = fdiv <2 x double> %63, <double 9.500000e+03, double 9.500000e+03>
  %65 = or <2 x i64> %58, <i64 2, i64 6>
  %66 = add nuw nsw <2 x i64> %65, %47
  %67 = trunc <2 x i64> %66 to <2 x i32>
  %68 = urem <2 x i32> %67, <i32 2100, i32 2100>
  %69 = sitofp <2 x i32> %68 to <2 x double>
  %70 = fdiv <2 x double> %69, <double 9.500000e+03, double 9.500000e+03>
  %71 = or <2 x i64> %58, <i64 3, i64 7>
  %72 = add nuw nsw <2 x i64> %71, %47
  %73 = trunc <2 x i64> %72 to <2 x i32>
  %74 = urem <2 x i32> %73, <i32 2100, i32 2100>
  %75 = sitofp <2 x i32> %74 to <2 x double>
  %76 = fdiv <2 x double> %75, <double 9.500000e+03, double 9.500000e+03>
  %77 = extractelement <2 x i64> %71, i64 0
  %78 = getelementptr [2100 x double], ptr %43, i64 %45, i64 %77
  %79 = shufflevector <2 x double> %56, <2 x double> %64, <4 x i32> <i32 0, i32 1, i32 2, i32 3>
  %80 = shufflevector <2 x double> %70, <2 x double> %76, <4 x i32> <i32 0, i32 1, i32 2, i32 3>
  %81 = shufflevector <4 x double> %79, <4 x double> %80, <8 x i32> <i32 0, i32 2, i32 4, i32 6, i32 1, i32 3, i32 5, i32 7>
  store <8 x double> %81, ptr %78, align 8, !tbaa !5
  %82 = add nuw i64 %49, 2
  %83 = add <2 x i64> %50, <i64 8, i64 8>
  %84 = icmp eq i64 %82, 524
  br i1 %84, label %85, label %48, !llvm.loop !13

85:                                               ; preds = %48
  %86 = getelementptr inbounds [2100 x double], ptr %3, i64 %45, i64 2096
  %87 = insertelement <2 x i64> poison, i64 %45, i64 0
  %88 = shufflevector <2 x i64> %87, <2 x i64> poison, <2 x i32> zeroinitializer
  %89 = trunc <2 x i64> %88 to <2 x i32>
  %90 = add <2 x i32> %89, <i32 2096, i32 2097>
  %91 = urem <2 x i32> %90, <i32 2100, i32 2100>
  %92 = sitofp <2 x i32> %91 to <2 x double>
  %93 = fdiv <2 x double> %92, <double 9.500000e+03, double 9.500000e+03>
  store <2 x double> %93, ptr %86, align 8, !tbaa !5
  %94 = getelementptr inbounds [2100 x double], ptr %3, i64 %45, i64 2098
  %95 = trunc <2 x i64> %88 to <2 x i32>
  %96 = add <2 x i32> %95, <i32 2098, i32 2099>
  %97 = urem <2 x i32> %96, <i32 2100, i32 2100>
  %98 = sitofp <2 x i32> %97 to <2 x double>
  %99 = fdiv <2 x double> %98, <double 9.500000e+03, double 9.500000e+03>
  store <2 x double> %99, ptr %94, align 8, !tbaa !5
  %100 = add nuw nsw i64 %45, 1
  %101 = icmp eq i64 %100, 1900
  br i1 %101, label %102, label %44, !llvm.loop !14

102:                                              ; preds = %85
  tail call void (...) @polybench_timer_start() #8
  tail call void @llvm.memset.p0.i64(ptr noundef nonnull align 8 dereferenceable(16800) %5, i8 0, i64 16800, i1 false), !tbaa !5
  %103 = getelementptr i8, ptr %5, i64 16800
  br label %104

104:                                              ; preds = %102, %264
  %105 = phi i64 [ %265, %264 ], [ 0, %102 ]
  %106 = mul nuw nsw i64 %105, 16800
  %107 = getelementptr i8, ptr %3, i64 %106
  %108 = add nuw i64 %106, 16800
  %109 = getelementptr i8, ptr %3, i64 %108
  %110 = shl nuw nsw i64 %105, 3
  %111 = getelementptr i8, ptr %6, i64 %110
  %112 = add nuw i64 %110, 8
  %113 = getelementptr i8, ptr %6, i64 %112
  %114 = getelementptr inbounds double, ptr %6, i64 %105
  store double 0.000000e+00, ptr %114, align 8, !tbaa !5
  br label %115

115:                                              ; preds = %115, %104
  %116 = phi i64 [ 0, %104 ], [ %141, %115 ]
  %117 = phi double [ 0.000000e+00, %104 ], [ %140, %115 ]
  %118 = getelementptr inbounds [2100 x double], ptr %3, i64 %105, i64 %116
  %119 = load double, ptr %118, align 8, !tbaa !5
  %120 = getelementptr inbounds double, ptr %4, i64 %116
  %121 = load double, ptr %120, align 8, !tbaa !5
  %122 = tail call double @llvm.fmuladd.f64(double %119, double %121, double %117)
  store double %122, ptr %114, align 8, !tbaa !5
  %123 = or i64 %116, 1
  %124 = getelementptr inbounds [2100 x double], ptr %3, i64 %105, i64 %123
  %125 = load double, ptr %124, align 8, !tbaa !5
  %126 = getelementptr inbounds double, ptr %4, i64 %123
  %127 = load double, ptr %126, align 8, !tbaa !5
  %128 = tail call double @llvm.fmuladd.f64(double %125, double %127, double %122)
  store double %128, ptr %114, align 8, !tbaa !5
  %129 = or i64 %116, 2
  %130 = getelementptr inbounds [2100 x double], ptr %3, i64 %105, i64 %129
  %131 = load double, ptr %130, align 8, !tbaa !5
  %132 = getelementptr inbounds double, ptr %4, i64 %129
  %133 = load double, ptr %132, align 8, !tbaa !5
  %134 = tail call double @llvm.fmuladd.f64(double %131, double %133, double %128)
  store double %134, ptr %114, align 8, !tbaa !5
  %135 = or i64 %116, 3
  %136 = getelementptr inbounds [2100 x double], ptr %3, i64 %105, i64 %135
  %137 = load double, ptr %136, align 8, !tbaa !5
  %138 = getelementptr inbounds double, ptr %4, i64 %135
  %139 = load double, ptr %138, align 8, !tbaa !5
  %140 = tail call double @llvm.fmuladd.f64(double %137, double %139, double %134)
  store double %140, ptr %114, align 8, !tbaa !5
  %141 = add nuw nsw i64 %116, 4
  %142 = icmp ult i64 %116, 2096
  br i1 %142, label %115, label %143, !llvm.loop !15

143:                                              ; preds = %115
  %144 = icmp ult ptr %5, %109
  %145 = icmp ult ptr %107, %103
  %146 = and i1 %144, %145
  %147 = icmp ult ptr %5, %113
  %148 = icmp ult ptr %111, %103
  %149 = and i1 %147, %148
  %150 = or i1 %146, %149
  br i1 %150, label %231, label %151

151:                                              ; preds = %143, %151
  %152 = phi i64 [ %229, %151 ], [ 0, %143 ]
  %153 = shl i64 %152, 2
  %154 = or i64 %153, 4
  %155 = getelementptr inbounds double, ptr %5, i64 %153
  %156 = getelementptr inbounds double, ptr %5, i64 %154
  %157 = load double, ptr %155, align 8, !tbaa !5, !alias.scope !16, !noalias !19
  %158 = load double, ptr %156, align 8, !tbaa !5, !alias.scope !16, !noalias !19
  %159 = insertelement <2 x double> poison, double %157, i64 0
  %160 = insertelement <2 x double> %159, double %158, i64 1
  %161 = getelementptr inbounds [2100 x double], ptr %3, i64 %105, i64 %153
  %162 = getelementptr inbounds [2100 x double], ptr %3, i64 %105, i64 %154
  %163 = load double, ptr %161, align 8, !tbaa !5, !alias.scope !22
  %164 = load double, ptr %162, align 8, !tbaa !5, !alias.scope !22
  %165 = insertelement <2 x double> poison, double %163, i64 0
  %166 = insertelement <2 x double> %165, double %164, i64 1
  %167 = load double, ptr %114, align 8, !tbaa !5, !alias.scope !23
  %168 = insertelement <2 x double> poison, double %167, i64 0
  %169 = shufflevector <2 x double> %168, <2 x double> poison, <2 x i32> zeroinitializer
  %170 = tail call <2 x double> @llvm.fmuladd.v2f64(<2 x double> %166, <2 x double> %169, <2 x double> %160)
  %171 = or i64 %153, 1
  %172 = or i64 %153, 5
  %173 = getelementptr inbounds double, ptr %5, i64 %171
  %174 = getelementptr inbounds double, ptr %5, i64 %172
  %175 = load double, ptr %173, align 8, !tbaa !5, !alias.scope !16, !noalias !19
  %176 = load double, ptr %174, align 8, !tbaa !5, !alias.scope !16, !noalias !19
  %177 = insertelement <2 x double> poison, double %175, i64 0
  %178 = insertelement <2 x double> %177, double %176, i64 1
  %179 = getelementptr inbounds [2100 x double], ptr %3, i64 %105, i64 %171
  %180 = getelementptr inbounds [2100 x double], ptr %3, i64 %105, i64 %172
  %181 = load double, ptr %179, align 8, !tbaa !5, !alias.scope !22
  %182 = load double, ptr %180, align 8, !tbaa !5, !alias.scope !22
  %183 = insertelement <2 x double> poison, double %181, i64 0
  %184 = insertelement <2 x double> %183, double %182, i64 1
  %185 = load double, ptr %114, align 8, !tbaa !5, !alias.scope !23
  %186 = insertelement <2 x double> poison, double %185, i64 0
  %187 = shufflevector <2 x double> %186, <2 x double> poison, <2 x i32> zeroinitializer
  %188 = tail call <2 x double> @llvm.fmuladd.v2f64(<2 x double> %184, <2 x double> %187, <2 x double> %178)
  %189 = or i64 %153, 2
  %190 = or i64 %153, 6
  %191 = getelementptr inbounds double, ptr %5, i64 %189
  %192 = getelementptr inbounds double, ptr %5, i64 %190
  %193 = load double, ptr %191, align 8, !tbaa !5, !alias.scope !16, !noalias !19
  %194 = load double, ptr %192, align 8, !tbaa !5, !alias.scope !16, !noalias !19
  %195 = insertelement <2 x double> poison, double %193, i64 0
  %196 = insertelement <2 x double> %195, double %194, i64 1
  %197 = getelementptr inbounds [2100 x double], ptr %3, i64 %105, i64 %189
  %198 = getelementptr inbounds [2100 x double], ptr %3, i64 %105, i64 %190
  %199 = load double, ptr %197, align 8, !tbaa !5, !alias.scope !22
  %200 = load double, ptr %198, align 8, !tbaa !5, !alias.scope !22
  %201 = insertelement <2 x double> poison, double %199, i64 0
  %202 = insertelement <2 x double> %201, double %200, i64 1
  %203 = load double, ptr %114, align 8, !tbaa !5, !alias.scope !23
  %204 = insertelement <2 x double> poison, double %203, i64 0
  %205 = shufflevector <2 x double> %204, <2 x double> poison, <2 x i32> zeroinitializer
  %206 = tail call <2 x double> @llvm.fmuladd.v2f64(<2 x double> %202, <2 x double> %205, <2 x double> %196)
  %207 = or i64 %153, 3
  %208 = or i64 %153, 7
  %209 = getelementptr inbounds double, ptr %5, i64 %207
  %210 = getelementptr inbounds double, ptr %5, i64 %208
  %211 = load double, ptr %209, align 8, !tbaa !5, !alias.scope !16, !noalias !19
  %212 = load double, ptr %210, align 8, !tbaa !5, !alias.scope !16, !noalias !19
  %213 = insertelement <2 x double> poison, double %211, i64 0
  %214 = insertelement <2 x double> %213, double %212, i64 1
  %215 = getelementptr inbounds [2100 x double], ptr %3, i64 %105, i64 %207
  %216 = getelementptr inbounds [2100 x double], ptr %3, i64 %105, i64 %208
  %217 = load double, ptr %215, align 8, !tbaa !5, !alias.scope !22
  %218 = load double, ptr %216, align 8, !tbaa !5, !alias.scope !22
  %219 = insertelement <2 x double> poison, double %217, i64 0
  %220 = insertelement <2 x double> %219, double %218, i64 1
  %221 = load double, ptr %114, align 8, !tbaa !5, !alias.scope !23
  %222 = insertelement <2 x double> poison, double %221, i64 0
  %223 = shufflevector <2 x double> %222, <2 x double> poison, <2 x i32> zeroinitializer
  %224 = tail call <2 x double> @llvm.fmuladd.v2f64(<2 x double> %220, <2 x double> %223, <2 x double> %214)
  %225 = getelementptr inbounds double, ptr %209, i64 -3
  %226 = shufflevector <2 x double> %170, <2 x double> %188, <4 x i32> <i32 0, i32 1, i32 2, i32 3>
  %227 = shufflevector <2 x double> %206, <2 x double> %224, <4 x i32> <i32 0, i32 1, i32 2, i32 3>
  %228 = shufflevector <4 x double> %226, <4 x double> %227, <8 x i32> <i32 0, i32 2, i32 4, i32 6, i32 1, i32 3, i32 5, i32 7>
  store <8 x double> %228, ptr %225, align 8, !tbaa !5
  %229 = add nuw i64 %152, 2
  %230 = icmp eq i64 %229, 524
  br i1 %230, label %231, label %151, !llvm.loop !24

231:                                              ; preds = %151, %143
  %232 = phi i64 [ 0, %143 ], [ 2096, %151 ]
  br label %233

233:                                              ; preds = %231, %233
  %234 = phi i64 [ %262, %233 ], [ %232, %231 ]
  %235 = getelementptr inbounds double, ptr %5, i64 %234
  %236 = load double, ptr %235, align 8, !tbaa !5
  %237 = getelementptr inbounds [2100 x double], ptr %3, i64 %105, i64 %234
  %238 = load double, ptr %237, align 8, !tbaa !5
  %239 = load double, ptr %114, align 8, !tbaa !5
  %240 = tail call double @llvm.fmuladd.f64(double %238, double %239, double %236)
  store double %240, ptr %235, align 8, !tbaa !5
  %241 = or i64 %234, 1
  %242 = getelementptr inbounds double, ptr %5, i64 %241
  %243 = load double, ptr %242, align 8, !tbaa !5
  %244 = getelementptr inbounds [2100 x double], ptr %3, i64 %105, i64 %241
  %245 = load double, ptr %244, align 8, !tbaa !5
  %246 = load double, ptr %114, align 8, !tbaa !5
  %247 = tail call double @llvm.fmuladd.f64(double %245, double %246, double %243)
  store double %247, ptr %242, align 8, !tbaa !5
  %248 = or i64 %234, 2
  %249 = getelementptr inbounds double, ptr %5, i64 %248
  %250 = load double, ptr %249, align 8, !tbaa !5
  %251 = getelementptr inbounds [2100 x double], ptr %3, i64 %105, i64 %248
  %252 = load double, ptr %251, align 8, !tbaa !5
  %253 = load double, ptr %114, align 8, !tbaa !5
  %254 = tail call double @llvm.fmuladd.f64(double %252, double %253, double %250)
  store double %254, ptr %249, align 8, !tbaa !5
  %255 = or i64 %234, 3
  %256 = getelementptr inbounds double, ptr %5, i64 %255
  %257 = load double, ptr %256, align 8, !tbaa !5
  %258 = getelementptr inbounds [2100 x double], ptr %3, i64 %105, i64 %255
  %259 = load double, ptr %258, align 8, !tbaa !5
  %260 = load double, ptr %114, align 8, !tbaa !5
  %261 = tail call double @llvm.fmuladd.f64(double %259, double %260, double %257)
  store double %261, ptr %256, align 8, !tbaa !5
  %262 = add nuw nsw i64 %234, 4
  %263 = icmp ult i64 %234, 2096
  br i1 %263, label %233, label %264, !llvm.loop !25

264:                                              ; preds = %233
  %265 = add nuw nsw i64 %105, 1
  %266 = icmp eq i64 %265, 1900
  br i1 %266, label %267, label %104, !llvm.loop !26

267:                                              ; preds = %264
  tail call void (...) @polybench_timer_stop() #8
  tail call void (...) @polybench_timer_print() #8
  %268 = icmp sgt i32 %0, 42
  br i1 %268, label %269, label %313

269:                                              ; preds = %267
  %270 = load ptr, ptr %1, align 8, !tbaa !27
  %271 = load i8, ptr %270, align 1
  %272 = icmp eq i8 %271, 0
  br i1 %272, label %273, label %313

273:                                              ; preds = %269
  %274 = load ptr, ptr @stderr, align 8, !tbaa !27
  %275 = tail call i64 @fwrite(ptr nonnull @.str.1, i64 22, i64 1, ptr %274) #9
  %276 = load ptr, ptr @stderr, align 8, !tbaa !27
  %277 = tail call i32 (ptr, ptr, ...) @fprintf(ptr noundef %276, ptr noundef nonnull @.str.2, ptr noundef nonnull @.str.3) #9
  br label %278

278:                                              ; preds = %286, %273
  %279 = phi i64 [ 0, %273 ], [ %306, %286 ]
  %280 = trunc i64 %279 to i16
  %281 = urem i16 %280, 20
  %282 = icmp eq i16 %281, 0
  br i1 %282, label %283, label %286

283:                                              ; preds = %278
  %284 = load ptr, ptr @stderr, align 8, !tbaa !27
  %285 = tail call i32 @fputc(i32 10, ptr %284)
  br label %286

286:                                              ; preds = %283, %278
  %287 = load ptr, ptr @stderr, align 8, !tbaa !27
  %288 = getelementptr inbounds double, ptr %5, i64 %279
  %289 = load double, ptr %288, align 8, !tbaa !5
  %290 = tail call i32 (ptr, ptr, ...) @fprintf(ptr noundef %287, ptr noundef nonnull @.str.5, double noundef %289) #9
  %291 = or i64 %279, 1
  %292 = load ptr, ptr @stderr, align 8, !tbaa !27
  %293 = getelementptr inbounds double, ptr %5, i64 %291
  %294 = load double, ptr %293, align 8, !tbaa !5
  %295 = tail call i32 (ptr, ptr, ...) @fprintf(ptr noundef %292, ptr noundef nonnull @.str.5, double noundef %294) #9
  %296 = or i64 %279, 2
  %297 = load ptr, ptr @stderr, align 8, !tbaa !27
  %298 = getelementptr inbounds double, ptr %5, i64 %296
  %299 = load double, ptr %298, align 8, !tbaa !5
  %300 = tail call i32 (ptr, ptr, ...) @fprintf(ptr noundef %297, ptr noundef nonnull @.str.5, double noundef %299) #9
  %301 = or i64 %279, 3
  %302 = load ptr, ptr @stderr, align 8, !tbaa !27
  %303 = getelementptr inbounds double, ptr %5, i64 %301
  %304 = load double, ptr %303, align 8, !tbaa !5
  %305 = tail call i32 (ptr, ptr, ...) @fprintf(ptr noundef %302, ptr noundef nonnull @.str.5, double noundef %304) #9
  %306 = add nuw nsw i64 %279, 4
  %307 = icmp ult i64 %279, 2096
  br i1 %307, label %278, label %308, !llvm.loop !29

308:                                              ; preds = %286
  %309 = load ptr, ptr @stderr, align 8, !tbaa !27
  %310 = tail call i32 (ptr, ptr, ...) @fprintf(ptr noundef %309, ptr noundef nonnull @.str.6, ptr noundef nonnull @.str.3) #9
  %311 = load ptr, ptr @stderr, align 8, !tbaa !27
  %312 = tail call i64 @fwrite(ptr nonnull @.str.7, i64 22, i64 1, ptr %311) #9
  br label %313

313:                                              ; preds = %308, %269, %267
  tail call void @free(ptr noundef %3) #8
  tail call void @free(ptr noundef %4) #8
  tail call void @free(ptr noundef nonnull %5) #8
  tail call void @free(ptr noundef %6) #8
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

; Function Attrs: nocallback nofree nounwind willreturn memory(argmem: write)
declare void @llvm.memset.p0.i64(ptr nocapture writeonly, i8, i64, i1 immarg) #6

; Function Attrs: nocallback nofree nosync nounwind speculatable willreturn memory(none)
declare <2 x double> @llvm.fmuladd.v2f64(<2 x double>, <2 x double>, <2 x double>) #7

attributes #0 = { nounwind uwtable "min-legal-vector-width"="0" "no-trapping-math"="true" "stack-protector-buffer-size"="8" "target-cpu"="x86-64" "target-features"="+cmov,+cx8,+fxsr,+mmx,+sse,+sse2,+x87" "tune-cpu"="generic" }
attributes #1 = { "no-trapping-math"="true" "stack-protector-buffer-size"="8" "target-cpu"="x86-64" "target-features"="+cmov,+cx8,+fxsr,+mmx,+sse,+sse2,+x87" "tune-cpu"="generic" }
attributes #2 = { mustprogress nounwind willreturn allockind("free") memory(argmem: readwrite, inaccessiblemem: readwrite) "alloc-family"="malloc" "no-trapping-math"="true" "stack-protector-buffer-size"="8" "target-cpu"="x86-64" "target-features"="+cmov,+cx8,+fxsr,+mmx,+sse,+sse2,+x87" "tune-cpu"="generic" }
attributes #3 = { mustprogress nocallback nofree nosync nounwind speculatable willreturn memory(none) }
attributes #4 = { nofree nounwind "no-trapping-math"="true" "stack-protector-buffer-size"="8" "target-cpu"="x86-64" "target-features"="+cmov,+cx8,+fxsr,+mmx,+sse,+sse2,+x87" "tune-cpu"="generic" }
attributes #5 = { nofree nounwind }
attributes #6 = { nocallback nofree nounwind willreturn memory(argmem: write) }
attributes #7 = { nocallback nofree nosync nounwind speculatable willreturn memory(none) }
attributes #8 = { nounwind }
attributes #9 = { cold }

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
!13 = distinct !{!13, !10, !11, !12}
!14 = distinct !{!14, !10}
!15 = distinct !{!15, !10}
!16 = !{!17}
!17 = distinct !{!17, !18}
!18 = distinct !{!18, !"LVerDomain"}
!19 = !{!20, !21}
!20 = distinct !{!20, !18}
!21 = distinct !{!21, !18}
!22 = !{!20}
!23 = !{!21}
!24 = distinct !{!24, !10, !11, !12}
!25 = distinct !{!25, !10, !11}
!26 = distinct !{!26, !10}
!27 = !{!28, !28, i64 0}
!28 = !{!"any pointer", !7, i64 0}
!29 = distinct !{!29, !10}
