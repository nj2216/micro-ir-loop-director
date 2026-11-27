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
  br label %54

54:                                               ; preds = %218, %53
  %55 = phi i32 [ 0, %53 ], [ %219, %218 ]
  br label %56

56:                                               ; preds = %134, %54
  %57 = phi i64 [ %136, %134 ], [ 0, %54 ]
  %58 = phi i64 [ %59, %134 ], [ 1, %54 ]
  %59 = add nuw nsw i64 %58, 1
  %60 = add nsw i64 %58, -1
  %61 = mul nuw nsw i64 %57, 10400
  %62 = add i64 %61, 31192
  %63 = getelementptr i8, ptr %3, i64 %62
  %64 = or i64 %61, 8
  %65 = getelementptr i8, ptr %3, i64 %64
  %66 = add i64 %61, 20792
  %67 = getelementptr i8, ptr %5, i64 %66
  %68 = add i64 %61, 10408
  %69 = getelementptr i8, ptr %5, i64 %68
  %70 = icmp ult ptr %69, %63
  %71 = icmp ult ptr %65, %67
  %72 = and i1 %70, %71
  br i1 %72, label %111, label %73

73:                                               ; preds = %56, %73
  %74 = phi i64 [ %109, %73 ], [ 0, %56 ]
  %75 = or i64 %74, 1
  %76 = getelementptr inbounds [1300 x double], ptr %3, i64 %58, i64 %75
  %77 = load <2 x double>, ptr %76, align 8, !tbaa !5, !alias.scope !15
  %78 = getelementptr inbounds double, ptr %76, i64 2
  %79 = load <2 x double>, ptr %78, align 8, !tbaa !5, !alias.scope !15
  %80 = getelementptr inbounds [1300 x double], ptr %3, i64 %58, i64 %74
  %81 = load <2 x double>, ptr %80, align 8, !tbaa !5, !alias.scope !15
  %82 = getelementptr inbounds double, ptr %80, i64 2
  %83 = load <2 x double>, ptr %82, align 8, !tbaa !5, !alias.scope !15
  %84 = fadd <2 x double> %77, %81
  %85 = fadd <2 x double> %79, %83
  %86 = or i64 %74, 2
  %87 = getelementptr inbounds [1300 x double], ptr %3, i64 %58, i64 %86
  %88 = load <2 x double>, ptr %87, align 8, !tbaa !5, !alias.scope !15
  %89 = getelementptr inbounds double, ptr %87, i64 2
  %90 = load <2 x double>, ptr %89, align 8, !tbaa !5, !alias.scope !15
  %91 = fadd <2 x double> %84, %88
  %92 = fadd <2 x double> %85, %90
  %93 = getelementptr inbounds [1300 x double], ptr %3, i64 %59, i64 %75
  %94 = load <2 x double>, ptr %93, align 8, !tbaa !5, !alias.scope !15
  %95 = getelementptr inbounds double, ptr %93, i64 2
  %96 = load <2 x double>, ptr %95, align 8, !tbaa !5, !alias.scope !15
  %97 = fadd <2 x double> %91, %94
  %98 = fadd <2 x double> %92, %96
  %99 = getelementptr inbounds [1300 x double], ptr %3, i64 %60, i64 %75
  %100 = load <2 x double>, ptr %99, align 8, !tbaa !5, !alias.scope !15
  %101 = getelementptr inbounds double, ptr %99, i64 2
  %102 = load <2 x double>, ptr %101, align 8, !tbaa !5, !alias.scope !15
  %103 = fadd <2 x double> %97, %100
  %104 = fadd <2 x double> %98, %102
  %105 = fmul <2 x double> %103, <double 2.000000e-01, double 2.000000e-01>
  %106 = fmul <2 x double> %104, <double 2.000000e-01, double 2.000000e-01>
  %107 = getelementptr inbounds [1300 x double], ptr %5, i64 %58, i64 %75
  store <2 x double> %105, ptr %107, align 8, !tbaa !5, !alias.scope !18, !noalias !15
  %108 = getelementptr inbounds double, ptr %107, i64 2
  store <2 x double> %106, ptr %108, align 8, !tbaa !5, !alias.scope !18, !noalias !15
  %109 = add nuw i64 %74, 4
  %110 = icmp eq i64 %109, 1296
  br i1 %110, label %111, label %73, !llvm.loop !20

111:                                              ; preds = %73, %56
  %112 = phi i64 [ 1, %56 ], [ 1297, %73 ]
  br label %113

113:                                              ; preds = %111, %113
  %114 = phi i64 [ %121, %113 ], [ %112, %111 ]
  %115 = getelementptr inbounds [1300 x double], ptr %3, i64 %58, i64 %114
  %116 = load double, ptr %115, align 8, !tbaa !5
  %117 = add nsw i64 %114, -1
  %118 = getelementptr inbounds [1300 x double], ptr %3, i64 %58, i64 %117
  %119 = load double, ptr %118, align 8, !tbaa !5
  %120 = fadd double %116, %119
  %121 = add nuw nsw i64 %114, 1
  %122 = getelementptr inbounds [1300 x double], ptr %3, i64 %58, i64 %121
  %123 = load double, ptr %122, align 8, !tbaa !5
  %124 = fadd double %120, %123
  %125 = getelementptr inbounds [1300 x double], ptr %3, i64 %59, i64 %114
  %126 = load double, ptr %125, align 8, !tbaa !5
  %127 = fadd double %124, %126
  %128 = getelementptr inbounds [1300 x double], ptr %3, i64 %60, i64 %114
  %129 = load double, ptr %128, align 8, !tbaa !5
  %130 = fadd double %127, %129
  %131 = fmul double %130, 2.000000e-01
  %132 = getelementptr inbounds [1300 x double], ptr %5, i64 %58, i64 %114
  store double %131, ptr %132, align 8, !tbaa !5
  %133 = icmp eq i64 %121, 1299
  br i1 %133, label %134, label %113, !llvm.loop !21

134:                                              ; preds = %113
  %135 = icmp eq i64 %59, 1299
  %136 = add i64 %57, 1
  br i1 %135, label %137, label %56, !llvm.loop !22

137:                                              ; preds = %134, %215
  %138 = phi i64 [ %217, %215 ], [ 0, %134 ]
  %139 = phi i64 [ %140, %215 ], [ 1, %134 ]
  %140 = add nuw nsw i64 %139, 1
  %141 = add nsw i64 %139, -1
  %142 = mul nuw nsw i64 %138, 10400
  %143 = add i64 %142, 31192
  %144 = getelementptr i8, ptr %5, i64 %143
  %145 = or i64 %142, 8
  %146 = getelementptr i8, ptr %5, i64 %145
  %147 = add i64 %142, 20792
  %148 = getelementptr i8, ptr %3, i64 %147
  %149 = add i64 %142, 10408
  %150 = getelementptr i8, ptr %3, i64 %149
  %151 = icmp ult ptr %150, %144
  %152 = icmp ult ptr %146, %148
  %153 = and i1 %151, %152
  br i1 %153, label %192, label %154

154:                                              ; preds = %137, %154
  %155 = phi i64 [ %190, %154 ], [ 0, %137 ]
  %156 = or i64 %155, 1
  %157 = getelementptr inbounds [1300 x double], ptr %5, i64 %139, i64 %156
  %158 = load <2 x double>, ptr %157, align 8, !tbaa !5, !alias.scope !23
  %159 = getelementptr inbounds double, ptr %157, i64 2
  %160 = load <2 x double>, ptr %159, align 8, !tbaa !5, !alias.scope !23
  %161 = getelementptr inbounds [1300 x double], ptr %5, i64 %139, i64 %155
  %162 = load <2 x double>, ptr %161, align 8, !tbaa !5, !alias.scope !23
  %163 = getelementptr inbounds double, ptr %161, i64 2
  %164 = load <2 x double>, ptr %163, align 8, !tbaa !5, !alias.scope !23
  %165 = fadd <2 x double> %158, %162
  %166 = fadd <2 x double> %160, %164
  %167 = or i64 %155, 2
  %168 = getelementptr inbounds [1300 x double], ptr %5, i64 %139, i64 %167
  %169 = load <2 x double>, ptr %168, align 8, !tbaa !5, !alias.scope !23
  %170 = getelementptr inbounds double, ptr %168, i64 2
  %171 = load <2 x double>, ptr %170, align 8, !tbaa !5, !alias.scope !23
  %172 = fadd <2 x double> %165, %169
  %173 = fadd <2 x double> %166, %171
  %174 = getelementptr inbounds [1300 x double], ptr %5, i64 %140, i64 %156
  %175 = load <2 x double>, ptr %174, align 8, !tbaa !5, !alias.scope !23
  %176 = getelementptr inbounds double, ptr %174, i64 2
  %177 = load <2 x double>, ptr %176, align 8, !tbaa !5, !alias.scope !23
  %178 = fadd <2 x double> %172, %175
  %179 = fadd <2 x double> %173, %177
  %180 = getelementptr inbounds [1300 x double], ptr %5, i64 %141, i64 %156
  %181 = load <2 x double>, ptr %180, align 8, !tbaa !5, !alias.scope !23
  %182 = getelementptr inbounds double, ptr %180, i64 2
  %183 = load <2 x double>, ptr %182, align 8, !tbaa !5, !alias.scope !23
  %184 = fadd <2 x double> %178, %181
  %185 = fadd <2 x double> %179, %183
  %186 = fmul <2 x double> %184, <double 2.000000e-01, double 2.000000e-01>
  %187 = fmul <2 x double> %185, <double 2.000000e-01, double 2.000000e-01>
  %188 = getelementptr inbounds [1300 x double], ptr %3, i64 %139, i64 %156
  store <2 x double> %186, ptr %188, align 8, !tbaa !5, !alias.scope !26, !noalias !23
  %189 = getelementptr inbounds double, ptr %188, i64 2
  store <2 x double> %187, ptr %189, align 8, !tbaa !5, !alias.scope !26, !noalias !23
  %190 = add nuw i64 %155, 4
  %191 = icmp eq i64 %190, 1296
  br i1 %191, label %192, label %154, !llvm.loop !28

192:                                              ; preds = %154, %137
  %193 = phi i64 [ 1, %137 ], [ 1297, %154 ]
  br label %194

194:                                              ; preds = %192, %194
  %195 = phi i64 [ %202, %194 ], [ %193, %192 ]
  %196 = getelementptr inbounds [1300 x double], ptr %5, i64 %139, i64 %195
  %197 = load double, ptr %196, align 8, !tbaa !5
  %198 = add nsw i64 %195, -1
  %199 = getelementptr inbounds [1300 x double], ptr %5, i64 %139, i64 %198
  %200 = load double, ptr %199, align 8, !tbaa !5
  %201 = fadd double %197, %200
  %202 = add nuw nsw i64 %195, 1
  %203 = getelementptr inbounds [1300 x double], ptr %5, i64 %139, i64 %202
  %204 = load double, ptr %203, align 8, !tbaa !5
  %205 = fadd double %201, %204
  %206 = getelementptr inbounds [1300 x double], ptr %5, i64 %140, i64 %195
  %207 = load double, ptr %206, align 8, !tbaa !5
  %208 = fadd double %205, %207
  %209 = getelementptr inbounds [1300 x double], ptr %5, i64 %141, i64 %195
  %210 = load double, ptr %209, align 8, !tbaa !5
  %211 = fadd double %208, %210
  %212 = fmul double %211, 2.000000e-01
  %213 = getelementptr inbounds [1300 x double], ptr %3, i64 %139, i64 %195
  store double %212, ptr %213, align 8, !tbaa !5
  %214 = icmp eq i64 %202, 1299
  br i1 %214, label %215, label %194, !llvm.loop !29

215:                                              ; preds = %194
  %216 = icmp eq i64 %140, 1299
  %217 = add i64 %138, 1
  br i1 %216, label %218, label %137, !llvm.loop !30

218:                                              ; preds = %215
  %219 = add nuw nsw i32 %55, 1
  %220 = icmp eq i32 %219, 500
  br i1 %220, label %221, label %54, !llvm.loop !31

221:                                              ; preds = %218
  tail call void (...) @polybench_timer_stop() #7
  tail call void (...) @polybench_timer_print() #7
  %222 = icmp sgt i32 %0, 42
  br i1 %222, label %223, label %259

223:                                              ; preds = %221
  %224 = load ptr, ptr %1, align 8, !tbaa !32
  %225 = load i8, ptr %224, align 1
  %226 = icmp eq i8 %225, 0
  br i1 %226, label %227, label %259

227:                                              ; preds = %223
  %228 = load ptr, ptr @stderr, align 8, !tbaa !32
  %229 = tail call i64 @fwrite(ptr nonnull @.str.1, i64 22, i64 1, ptr %228) #8
  %230 = load ptr, ptr @stderr, align 8, !tbaa !32
  %231 = tail call i32 (ptr, ptr, ...) @fprintf(ptr noundef %230, ptr noundef nonnull @.str.2, ptr noundef nonnull @.str.3) #8
  br label %232

232:                                              ; preds = %251, %227
  %233 = phi i64 [ 0, %227 ], [ %252, %251 ]
  %234 = mul nuw nsw i64 %233, 1300
  br label %235

235:                                              ; preds = %244, %232
  %236 = phi i64 [ 0, %232 ], [ %249, %244 ]
  %237 = add nuw nsw i64 %236, %234
  %238 = trunc i64 %237 to i32
  %239 = urem i32 %238, 20
  %240 = icmp eq i32 %239, 0
  br i1 %240, label %241, label %244

241:                                              ; preds = %235
  %242 = load ptr, ptr @stderr, align 8, !tbaa !32
  %243 = tail call i32 @fputc(i32 10, ptr %242)
  br label %244

244:                                              ; preds = %241, %235
  %245 = load ptr, ptr @stderr, align 8, !tbaa !32
  %246 = getelementptr inbounds [1300 x double], ptr %3, i64 %233, i64 %236
  %247 = load double, ptr %246, align 8, !tbaa !5
  %248 = tail call i32 (ptr, ptr, ...) @fprintf(ptr noundef %245, ptr noundef nonnull @.str.5, double noundef %247) #8
  %249 = add nuw nsw i64 %236, 1
  %250 = icmp eq i64 %249, 1300
  br i1 %250, label %251, label %235, !llvm.loop !34

251:                                              ; preds = %244
  %252 = add nuw nsw i64 %233, 1
  %253 = icmp eq i64 %252, 1300
  br i1 %253, label %254, label %232, !llvm.loop !35

254:                                              ; preds = %251
  %255 = load ptr, ptr @stderr, align 8, !tbaa !32
  %256 = tail call i32 (ptr, ptr, ...) @fprintf(ptr noundef %255, ptr noundef nonnull @.str.6, ptr noundef nonnull @.str.3) #8
  %257 = load ptr, ptr @stderr, align 8, !tbaa !32
  %258 = tail call i64 @fwrite(ptr nonnull @.str.7, i64 22, i64 1, ptr %257) #8
  br label %259

259:                                              ; preds = %254, %223, %221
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
!15 = !{!16}
!16 = distinct !{!16, !17}
!17 = distinct !{!17, !"LVerDomain"}
!18 = !{!19}
!19 = distinct !{!19, !17}
!20 = distinct !{!20, !10, !11, !12}
!21 = distinct !{!21, !10, !11}
!22 = distinct !{!22, !10}
!23 = !{!24}
!24 = distinct !{!24, !25}
!25 = distinct !{!25, !"LVerDomain"}
!26 = !{!27}
!27 = distinct !{!27, !25}
!28 = distinct !{!28, !10, !11, !12}
!29 = distinct !{!29, !10, !11}
!30 = distinct !{!30, !10}
!31 = distinct !{!31, !10}
!32 = !{!33, !33, i64 0}
!33 = !{!"any pointer", !7, i64 0}
!34 = distinct !{!34, !10}
!35 = distinct !{!35, !10}
