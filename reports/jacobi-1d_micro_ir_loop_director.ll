; ModuleID = '/home/jeevan/polybench/stencils/jacobi-1d/jacobi-1d.c'
source_filename = "/home/jeevan/polybench/stencils/jacobi-1d/jacobi-1d.c"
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
  %3 = tail call ptr @polybench_alloc_data(i64 noundef 2000, i32 noundef 8) #5
  %4 = tail call ptr @polybench_alloc_data(i64 noundef 2000, i32 noundef 8) #5
  %5 = getelementptr i8, ptr %3, i64 16000
  %6 = getelementptr i8, ptr %4, i64 16000
  %7 = icmp ult ptr %3, %6
  %8 = icmp ult ptr %4, %5
  %9 = and i1 %7, %8
  br i1 %9, label %57, label %10

10:                                               ; preds = %2
  %11 = getelementptr double, ptr %3, i64 -3
  %12 = getelementptr double, ptr %4, i64 -3
  br label %13

13:                                               ; preds = %10, %13
  %14 = phi i64 [ %54, %13 ], [ 0, %10 ]
  %15 = phi <2 x i32> [ %55, %13 ], [ <i32 0, i32 4>, %10 ]
  %16 = shl i64 %14, 2
  %17 = sitofp <2 x i32> %15 to <2 x double>
  %18 = fadd <2 x double> %17, <double 2.000000e+00, double 2.000000e+00>
  %19 = fdiv <2 x double> %18, <double 2.000000e+03, double 2.000000e+03>
  %20 = fadd <2 x double> %17, <double 3.000000e+00, double 3.000000e+00>
  %21 = fdiv <2 x double> %20, <double 2.000000e+03, double 2.000000e+03>
  %22 = insertelement <2 x i64> poison, i64 %16, i64 0
  %23 = shufflevector <2 x i64> %22, <2 x i64> poison, <2 x i32> zeroinitializer
  %24 = trunc <2 x i64> %23 to <2 x i32>
  %25 = or <2 x i32> %24, <i32 1, i32 5>
  %26 = sitofp <2 x i32> %25 to <2 x double>
  %27 = fadd <2 x double> %26, <double 2.000000e+00, double 2.000000e+00>
  %28 = fdiv <2 x double> %27, <double 2.000000e+03, double 2.000000e+03>
  %29 = fadd <2 x double> %26, <double 3.000000e+00, double 3.000000e+00>
  %30 = fdiv <2 x double> %29, <double 2.000000e+03, double 2.000000e+03>
  %31 = trunc <2 x i64> %23 to <2 x i32>
  %32 = or <2 x i32> %31, <i32 2, i32 6>
  %33 = sitofp <2 x i32> %32 to <2 x double>
  %34 = fadd <2 x double> %33, <double 2.000000e+00, double 2.000000e+00>
  %35 = fdiv <2 x double> %34, <double 2.000000e+03, double 2.000000e+03>
  %36 = fadd <2 x double> %33, <double 3.000000e+00, double 3.000000e+00>
  %37 = fdiv <2 x double> %36, <double 2.000000e+03, double 2.000000e+03>
  %38 = or <2 x i64> %23, <i64 3, i64 7>
  %39 = trunc <2 x i64> %38 to <2 x i32>
  %40 = sitofp <2 x i32> %39 to <2 x double>
  %41 = fadd <2 x double> %40, <double 2.000000e+00, double 2.000000e+00>
  %42 = fdiv <2 x double> %41, <double 2.000000e+03, double 2.000000e+03>
  %43 = extractelement <2 x i64> %38, i64 0
  %44 = getelementptr double, ptr %11, i64 %43
  %45 = shufflevector <2 x double> %19, <2 x double> %28, <4 x i32> <i32 0, i32 1, i32 2, i32 3>
  %46 = shufflevector <2 x double> %35, <2 x double> %42, <4 x i32> <i32 0, i32 1, i32 2, i32 3>
  %47 = shufflevector <4 x double> %45, <4 x double> %46, <8 x i32> <i32 0, i32 2, i32 4, i32 6, i32 1, i32 3, i32 5, i32 7>
  store <8 x double> %47, ptr %44, align 8, !tbaa !5
  %48 = fadd <2 x double> %40, <double 3.000000e+00, double 3.000000e+00>
  %49 = fdiv <2 x double> %48, <double 2.000000e+03, double 2.000000e+03>
  %50 = getelementptr double, ptr %12, i64 %43
  %51 = shufflevector <2 x double> %21, <2 x double> %30, <4 x i32> <i32 0, i32 1, i32 2, i32 3>
  %52 = shufflevector <2 x double> %37, <2 x double> %49, <4 x i32> <i32 0, i32 1, i32 2, i32 3>
  %53 = shufflevector <4 x double> %51, <4 x double> %52, <8 x i32> <i32 0, i32 2, i32 4, i32 6, i32 1, i32 3, i32 5, i32 7>
  store <8 x double> %53, ptr %50, align 8, !tbaa !5
  %54 = add nuw i64 %14, 2
  %55 = add <2 x i32> %15, <i32 8, i32 8>
  %56 = icmp eq i64 %54, 500
  br i1 %56, label %96, label %13, !llvm.loop !9

57:                                               ; preds = %2, %57
  %58 = phi i64 [ %94, %57 ], [ 0, %2 ]
  %59 = trunc i64 %58 to i32
  %60 = sitofp i32 %59 to double
  %61 = fadd double %60, 2.000000e+00
  %62 = fdiv double %61, 2.000000e+03
  %63 = getelementptr inbounds double, ptr %3, i64 %58
  store double %62, ptr %63, align 8, !tbaa !5
  %64 = fadd double %60, 3.000000e+00
  %65 = fdiv double %64, 2.000000e+03
  %66 = getelementptr inbounds double, ptr %4, i64 %58
  store double %65, ptr %66, align 8, !tbaa !5
  %67 = or i64 %58, 1
  %68 = trunc i64 %67 to i32
  %69 = sitofp i32 %68 to double
  %70 = fadd double %69, 2.000000e+00
  %71 = fdiv double %70, 2.000000e+03
  %72 = getelementptr inbounds double, ptr %3, i64 %67
  store double %71, ptr %72, align 8, !tbaa !5
  %73 = fadd double %69, 3.000000e+00
  %74 = fdiv double %73, 2.000000e+03
  %75 = getelementptr inbounds double, ptr %4, i64 %67
  store double %74, ptr %75, align 8, !tbaa !5
  %76 = or i64 %58, 2
  %77 = trunc i64 %76 to i32
  %78 = sitofp i32 %77 to double
  %79 = fadd double %78, 2.000000e+00
  %80 = fdiv double %79, 2.000000e+03
  %81 = getelementptr inbounds double, ptr %3, i64 %76
  store double %80, ptr %81, align 8, !tbaa !5
  %82 = fadd double %78, 3.000000e+00
  %83 = fdiv double %82, 2.000000e+03
  %84 = getelementptr inbounds double, ptr %4, i64 %76
  store double %83, ptr %84, align 8, !tbaa !5
  %85 = or i64 %58, 3
  %86 = trunc i64 %85 to i32
  %87 = sitofp i32 %86 to double
  %88 = fadd double %87, 2.000000e+00
  %89 = fdiv double %88, 2.000000e+03
  %90 = getelementptr inbounds double, ptr %3, i64 %85
  store double %89, ptr %90, align 8, !tbaa !5
  %91 = fadd double %87, 3.000000e+00
  %92 = fdiv double %91, 2.000000e+03
  %93 = getelementptr inbounds double, ptr %4, i64 %85
  store double %92, ptr %93, align 8, !tbaa !5
  %94 = add nuw nsw i64 %58, 4
  %95 = icmp ult i64 %58, 1996
  br i1 %95, label %57, label %96, !llvm.loop !13

96:                                               ; preds = %13, %57
  tail call void (...) @polybench_timer_start() #5
  %97 = getelementptr i8, ptr %3, i64 8
  %98 = getelementptr i8, ptr %3, i64 15992
  %99 = getelementptr i8, ptr %4, i64 16000
  %100 = getelementptr i8, ptr %4, i64 8
  %101 = getelementptr i8, ptr %4, i64 15992
  %102 = getelementptr i8, ptr %3, i64 16000
  %103 = icmp ult ptr %100, %102
  %104 = icmp ult ptr %3, %101
  %105 = and i1 %103, %104
  %106 = getelementptr double, ptr %4, i64 -1
  %107 = icmp ult ptr %97, %99
  %108 = icmp ult ptr %4, %98
  %109 = and i1 %107, %108
  %110 = getelementptr double, ptr %3, i64 -1
  br label %111

111:                                              ; preds = %96, %216
  %112 = phi i32 [ 0, %96 ], [ %217, %216 ]
  br i1 %105, label %138, label %113

113:                                              ; preds = %111, %113
  %114 = phi i64 [ %136, %113 ], [ 0, %111 ]
  %115 = shl i64 %114, 1
  %116 = getelementptr inbounds double, ptr %3, i64 %115
  %117 = load <4 x double>, ptr %116, align 8, !tbaa !5
  %118 = shufflevector <4 x double> %117, <4 x double> poison, <2 x i32> <i32 0, i32 2>
  %119 = shufflevector <4 x double> %117, <4 x double> poison, <2 x i32> <i32 1, i32 3>
  %120 = fadd <2 x double> %118, %119
  %121 = or i64 %115, 2
  %122 = getelementptr inbounds double, ptr %3, i64 %121
  %123 = getelementptr inbounds double, ptr %122, i64 -1
  %124 = load <4 x double>, ptr %123, align 8, !tbaa !5
  %125 = shufflevector <4 x double> %124, <4 x double> poison, <2 x i32> <i32 1, i32 3>
  %126 = fadd <2 x double> %120, %125
  %127 = fmul <2 x double> %126, <double 3.333300e-01, double 3.333300e-01>
  %128 = load <4 x double>, ptr %122, align 8, !tbaa !5
  %129 = shufflevector <4 x double> %128, <4 x double> poison, <2 x i32> <i32 1, i32 3>
  %130 = fadd <4 x double> %124, %128
  %131 = shufflevector <4 x double> %130, <4 x double> poison, <2 x i32> <i32 0, i32 2>
  %132 = fadd <2 x double> %131, %129
  %133 = fmul <2 x double> %132, <double 3.333300e-01, double 3.333300e-01>
  %134 = getelementptr double, ptr %106, i64 %121
  %135 = shufflevector <2 x double> %127, <2 x double> %133, <4 x i32> <i32 0, i32 2, i32 1, i32 3>
  store <4 x double> %135, ptr %134, align 8, !tbaa !5
  %136 = add nuw i64 %114, 2
  %137 = icmp eq i64 %136, 998
  br i1 %137, label %138, label %113, !llvm.loop !14

138:                                              ; preds = %113, %111
  %139 = phi i64 [ 1, %111 ], [ 1997, %113 ]
  br label %140

140:                                              ; preds = %138, %140
  %141 = phi i64 [ %157, %140 ], [ %139, %138 ]
  %142 = add nsw i64 %141, -1
  %143 = getelementptr inbounds double, ptr %3, i64 %142
  %144 = load double, ptr %143, align 8, !tbaa !5
  %145 = getelementptr inbounds double, ptr %3, i64 %141
  %146 = load double, ptr %145, align 8, !tbaa !5
  %147 = fadd double %144, %146
  %148 = add nuw nsw i64 %141, 1
  %149 = getelementptr inbounds double, ptr %3, i64 %148
  %150 = load double, ptr %149, align 8, !tbaa !5
  %151 = fadd double %147, %150
  %152 = fmul double %151, 3.333300e-01
  %153 = getelementptr inbounds double, ptr %4, i64 %141
  store double %152, ptr %153, align 8, !tbaa !5
  %154 = load double, ptr %145, align 8, !tbaa !5
  %155 = load double, ptr %149, align 8, !tbaa !5
  %156 = fadd double %154, %155
  %157 = add nuw nsw i64 %141, 2
  %158 = getelementptr inbounds double, ptr %3, i64 %157
  %159 = load double, ptr %158, align 8, !tbaa !5
  %160 = fadd double %156, %159
  %161 = fmul double %160, 3.333300e-01
  %162 = getelementptr inbounds double, ptr %4, i64 %148
  store double %161, ptr %162, align 8, !tbaa !5
  %163 = icmp ult i64 %141, 1997
  br i1 %163, label %140, label %164, !llvm.loop !15

164:                                              ; preds = %140
  br i1 %109, label %190, label %165

165:                                              ; preds = %164, %165
  %166 = phi i64 [ %188, %165 ], [ 0, %164 ]
  %167 = shl i64 %166, 1
  %168 = getelementptr inbounds double, ptr %4, i64 %167
  %169 = load <4 x double>, ptr %168, align 8, !tbaa !5
  %170 = shufflevector <4 x double> %169, <4 x double> poison, <2 x i32> <i32 0, i32 2>
  %171 = shufflevector <4 x double> %169, <4 x double> poison, <2 x i32> <i32 1, i32 3>
  %172 = fadd <2 x double> %170, %171
  %173 = or i64 %167, 2
  %174 = getelementptr inbounds double, ptr %4, i64 %173
  %175 = getelementptr inbounds double, ptr %174, i64 -1
  %176 = load <4 x double>, ptr %175, align 8, !tbaa !5
  %177 = shufflevector <4 x double> %176, <4 x double> poison, <2 x i32> <i32 1, i32 3>
  %178 = fadd <2 x double> %172, %177
  %179 = fmul <2 x double> %178, <double 3.333300e-01, double 3.333300e-01>
  %180 = load <4 x double>, ptr %174, align 8, !tbaa !5
  %181 = shufflevector <4 x double> %180, <4 x double> poison, <2 x i32> <i32 1, i32 3>
  %182 = fadd <4 x double> %176, %180
  %183 = shufflevector <4 x double> %182, <4 x double> poison, <2 x i32> <i32 0, i32 2>
  %184 = fadd <2 x double> %183, %181
  %185 = fmul <2 x double> %184, <double 3.333300e-01, double 3.333300e-01>
  %186 = getelementptr double, ptr %110, i64 %173
  %187 = shufflevector <2 x double> %179, <2 x double> %185, <4 x i32> <i32 0, i32 2, i32 1, i32 3>
  store <4 x double> %187, ptr %186, align 8, !tbaa !5
  %188 = add nuw i64 %166, 2
  %189 = icmp eq i64 %188, 998
  br i1 %189, label %190, label %165, !llvm.loop !16

190:                                              ; preds = %165, %164
  %191 = phi i64 [ 1, %164 ], [ 1997, %165 ]
  br label %192

192:                                              ; preds = %190, %192
  %193 = phi i64 [ %209, %192 ], [ %191, %190 ]
  %194 = add nsw i64 %193, -1
  %195 = getelementptr inbounds double, ptr %4, i64 %194
  %196 = load double, ptr %195, align 8, !tbaa !5
  %197 = getelementptr inbounds double, ptr %4, i64 %193
  %198 = load double, ptr %197, align 8, !tbaa !5
  %199 = fadd double %196, %198
  %200 = add nuw nsw i64 %193, 1
  %201 = getelementptr inbounds double, ptr %4, i64 %200
  %202 = load double, ptr %201, align 8, !tbaa !5
  %203 = fadd double %199, %202
  %204 = fmul double %203, 3.333300e-01
  %205 = getelementptr inbounds double, ptr %3, i64 %193
  store double %204, ptr %205, align 8, !tbaa !5
  %206 = load double, ptr %197, align 8, !tbaa !5
  %207 = load double, ptr %201, align 8, !tbaa !5
  %208 = fadd double %206, %207
  %209 = add nuw nsw i64 %193, 2
  %210 = getelementptr inbounds double, ptr %4, i64 %209
  %211 = load double, ptr %210, align 8, !tbaa !5
  %212 = fadd double %208, %211
  %213 = fmul double %212, 3.333300e-01
  %214 = getelementptr inbounds double, ptr %3, i64 %200
  store double %213, ptr %214, align 8, !tbaa !5
  %215 = icmp ult i64 %193, 1997
  br i1 %215, label %192, label %216, !llvm.loop !17

216:                                              ; preds = %192
  %217 = add nuw nsw i32 %112, 1
  %218 = icmp eq i32 %217, 500
  br i1 %218, label %219, label %111, !llvm.loop !18

219:                                              ; preds = %216
  tail call void (...) @polybench_timer_stop() #5
  tail call void (...) @polybench_timer_print() #5
  %220 = icmp sgt i32 %0, 42
  br i1 %220, label %221, label %265

221:                                              ; preds = %219
  %222 = load ptr, ptr %1, align 8, !tbaa !19
  %223 = load i8, ptr %222, align 1
  %224 = icmp eq i8 %223, 0
  br i1 %224, label %225, label %265

225:                                              ; preds = %221
  %226 = load ptr, ptr @stderr, align 8, !tbaa !19
  %227 = tail call i64 @fwrite(ptr nonnull @.str.1, i64 22, i64 1, ptr %226) #6
  %228 = load ptr, ptr @stderr, align 8, !tbaa !19
  %229 = tail call i32 (ptr, ptr, ...) @fprintf(ptr noundef %228, ptr noundef nonnull @.str.2, ptr noundef nonnull @.str.3) #6
  br label %230

230:                                              ; preds = %238, %225
  %231 = phi i64 [ 0, %225 ], [ %258, %238 ]
  %232 = trunc i64 %231 to i16
  %233 = urem i16 %232, 20
  %234 = icmp eq i16 %233, 0
  br i1 %234, label %235, label %238

235:                                              ; preds = %230
  %236 = load ptr, ptr @stderr, align 8, !tbaa !19
  %237 = tail call i32 @fputc(i32 10, ptr %236)
  br label %238

238:                                              ; preds = %235, %230
  %239 = load ptr, ptr @stderr, align 8, !tbaa !19
  %240 = getelementptr inbounds double, ptr %3, i64 %231
  %241 = load double, ptr %240, align 8, !tbaa !5
  %242 = tail call i32 (ptr, ptr, ...) @fprintf(ptr noundef %239, ptr noundef nonnull @.str.5, double noundef %241) #6
  %243 = or i64 %231, 1
  %244 = load ptr, ptr @stderr, align 8, !tbaa !19
  %245 = getelementptr inbounds double, ptr %3, i64 %243
  %246 = load double, ptr %245, align 8, !tbaa !5
  %247 = tail call i32 (ptr, ptr, ...) @fprintf(ptr noundef %244, ptr noundef nonnull @.str.5, double noundef %246) #6
  %248 = or i64 %231, 2
  %249 = load ptr, ptr @stderr, align 8, !tbaa !19
  %250 = getelementptr inbounds double, ptr %3, i64 %248
  %251 = load double, ptr %250, align 8, !tbaa !5
  %252 = tail call i32 (ptr, ptr, ...) @fprintf(ptr noundef %249, ptr noundef nonnull @.str.5, double noundef %251) #6
  %253 = or i64 %231, 3
  %254 = load ptr, ptr @stderr, align 8, !tbaa !19
  %255 = getelementptr inbounds double, ptr %3, i64 %253
  %256 = load double, ptr %255, align 8, !tbaa !5
  %257 = tail call i32 (ptr, ptr, ...) @fprintf(ptr noundef %254, ptr noundef nonnull @.str.5, double noundef %256) #6
  %258 = add nuw nsw i64 %231, 4
  %259 = icmp ult i64 %231, 1996
  br i1 %259, label %230, label %260, !llvm.loop !21

260:                                              ; preds = %238
  %261 = load ptr, ptr @stderr, align 8, !tbaa !19
  %262 = tail call i32 (ptr, ptr, ...) @fprintf(ptr noundef %261, ptr noundef nonnull @.str.6, ptr noundef nonnull @.str.3) #6
  %263 = load ptr, ptr @stderr, align 8, !tbaa !19
  %264 = tail call i64 @fwrite(ptr nonnull @.str.7, i64 22, i64 1, ptr %263) #6
  br label %265

265:                                              ; preds = %260, %221, %219
  tail call void @free(ptr noundef nonnull %3) #5
  tail call void @free(ptr noundef %4) #5
  ret i32 0
}

declare ptr @polybench_alloc_data(i64 noundef, i32 noundef) local_unnamed_addr #1

declare void @polybench_timer_start(...) local_unnamed_addr #1

declare void @polybench_timer_stop(...) local_unnamed_addr #1

declare void @polybench_timer_print(...) local_unnamed_addr #1

; Function Attrs: mustprogress nounwind willreturn allockind("free") memory(argmem: readwrite, inaccessiblemem: readwrite)
declare void @free(ptr allocptr nocapture noundef) local_unnamed_addr #2

; Function Attrs: nofree nounwind
declare noundef i32 @fprintf(ptr nocapture noundef, ptr nocapture noundef readonly, ...) local_unnamed_addr #3

; Function Attrs: nofree nounwind
declare noundef i64 @fwrite(ptr nocapture noundef, i64 noundef, i64 noundef, ptr nocapture noundef) local_unnamed_addr #4

; Function Attrs: nofree nounwind
declare noundef i32 @fputc(i32 noundef, ptr nocapture noundef) local_unnamed_addr #4

attributes #0 = { nounwind uwtable "min-legal-vector-width"="0" "no-trapping-math"="true" "stack-protector-buffer-size"="8" "target-cpu"="x86-64" "target-features"="+cmov,+cx8,+fxsr,+mmx,+sse,+sse2,+x87" "tune-cpu"="generic" }
attributes #1 = { "no-trapping-math"="true" "stack-protector-buffer-size"="8" "target-cpu"="x86-64" "target-features"="+cmov,+cx8,+fxsr,+mmx,+sse,+sse2,+x87" "tune-cpu"="generic" }
attributes #2 = { mustprogress nounwind willreturn allockind("free") memory(argmem: readwrite, inaccessiblemem: readwrite) "alloc-family"="malloc" "no-trapping-math"="true" "stack-protector-buffer-size"="8" "target-cpu"="x86-64" "target-features"="+cmov,+cx8,+fxsr,+mmx,+sse,+sse2,+x87" "tune-cpu"="generic" }
attributes #3 = { nofree nounwind "no-trapping-math"="true" "stack-protector-buffer-size"="8" "target-cpu"="x86-64" "target-features"="+cmov,+cx8,+fxsr,+mmx,+sse,+sse2,+x87" "tune-cpu"="generic" }
attributes #4 = { nofree nounwind }
attributes #5 = { nounwind }
attributes #6 = { cold }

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
!14 = distinct !{!14, !10, !11, !12}
!15 = distinct !{!15, !10, !11}
!16 = distinct !{!16, !10, !11, !12}
!17 = distinct !{!17, !10, !11}
!18 = distinct !{!18, !10}
!19 = !{!20, !20, i64 0}
!20 = !{!"any pointer", !7, i64 0}
!21 = distinct !{!21, !10}
