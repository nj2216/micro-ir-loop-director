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
  %5 = ptrtoint ptr %4 to i64
  %6 = ptrtoint ptr %3 to i64
  %7 = sub i64 %5, %6
  %8 = icmp ult i64 %7, 16
  br i1 %8, label %31, label %9

9:                                                ; preds = %2, %9
  %10 = phi i64 [ %28, %9 ], [ 0, %2 ]
  %11 = phi <2 x i32> [ %29, %9 ], [ <i32 0, i32 1>, %2 ]
  %12 = sitofp <2 x i32> %11 to <2 x double>
  %13 = fadd <2 x double> %12, <double 2.000000e+00, double 2.000000e+00>
  %14 = fdiv <2 x double> %13, <double 2.000000e+03, double 2.000000e+03>
  %15 = getelementptr inbounds double, ptr %3, i64 %10
  store <2 x double> %14, ptr %15, align 8, !tbaa !5
  %16 = fadd <2 x double> %12, <double 3.000000e+00, double 3.000000e+00>
  %17 = fdiv <2 x double> %16, <double 2.000000e+03, double 2.000000e+03>
  %18 = getelementptr inbounds double, ptr %4, i64 %10
  store <2 x double> %17, ptr %18, align 8, !tbaa !5
  %19 = or i64 %10, 2
  %20 = add <2 x i32> %11, <i32 2, i32 2>
  %21 = sitofp <2 x i32> %20 to <2 x double>
  %22 = fadd <2 x double> %21, <double 2.000000e+00, double 2.000000e+00>
  %23 = fdiv <2 x double> %22, <double 2.000000e+03, double 2.000000e+03>
  %24 = getelementptr inbounds double, ptr %3, i64 %19
  store <2 x double> %23, ptr %24, align 8, !tbaa !5
  %25 = fadd <2 x double> %21, <double 3.000000e+00, double 3.000000e+00>
  %26 = fdiv <2 x double> %25, <double 2.000000e+03, double 2.000000e+03>
  %27 = getelementptr inbounds double, ptr %4, i64 %19
  store <2 x double> %26, ptr %27, align 8, !tbaa !5
  %28 = add nuw nsw i64 %10, 4
  %29 = add <2 x i32> %11, <i32 4, i32 4>
  %30 = icmp eq i64 %28, 2000
  br i1 %30, label %52, label %9, !llvm.loop !9

31:                                               ; preds = %2, %31
  %32 = phi i64 [ %50, %31 ], [ 0, %2 ]
  %33 = trunc i64 %32 to i32
  %34 = sitofp i32 %33 to double
  %35 = fadd double %34, 2.000000e+00
  %36 = fdiv double %35, 2.000000e+03
  %37 = getelementptr inbounds double, ptr %3, i64 %32
  store double %36, ptr %37, align 8, !tbaa !5
  %38 = fadd double %34, 3.000000e+00
  %39 = fdiv double %38, 2.000000e+03
  %40 = getelementptr inbounds double, ptr %4, i64 %32
  store double %39, ptr %40, align 8, !tbaa !5
  %41 = or i64 %32, 1
  %42 = trunc i64 %41 to i32
  %43 = sitofp i32 %42 to double
  %44 = fadd double %43, 2.000000e+00
  %45 = fdiv double %44, 2.000000e+03
  %46 = getelementptr inbounds double, ptr %3, i64 %41
  store double %45, ptr %46, align 8, !tbaa !5
  %47 = fadd double %43, 3.000000e+00
  %48 = fdiv double %47, 2.000000e+03
  %49 = getelementptr inbounds double, ptr %4, i64 %41
  store double %48, ptr %49, align 8, !tbaa !5
  %50 = add nuw nsw i64 %32, 2
  %51 = icmp eq i64 %50, 2000
  br i1 %51, label %52, label %31, !llvm.loop !13

52:                                               ; preds = %9, %31
  tail call void (...) @polybench_timer_start() #5
  %53 = getelementptr i8, ptr %3, i64 8
  %54 = getelementptr i8, ptr %3, i64 15992
  %55 = getelementptr i8, ptr %4, i64 16000
  %56 = getelementptr i8, ptr %4, i64 8
  %57 = getelementptr i8, ptr %4, i64 15992
  %58 = getelementptr i8, ptr %3, i64 16000
  %59 = icmp ult ptr %56, %58
  %60 = icmp ult ptr %3, %57
  %61 = and i1 %59, %60
  %62 = icmp ult ptr %53, %55
  %63 = icmp ult ptr %4, %54
  %64 = and i1 %62, %63
  br label %65

65:                                               ; preds = %52, %176
  %66 = phi i32 [ 0, %52 ], [ %177, %176 ]
  br i1 %61, label %93, label %67

67:                                               ; preds = %65, %67
  %68 = phi i64 [ %91, %67 ], [ 0, %65 ]
  %69 = or i64 %68, 1
  %70 = getelementptr inbounds double, ptr %3, i64 %68
  %71 = load <2 x double>, ptr %70, align 8, !tbaa !5, !alias.scope !14
  %72 = getelementptr inbounds double, ptr %70, i64 2
  %73 = load <2 x double>, ptr %72, align 8, !tbaa !5, !alias.scope !14
  %74 = getelementptr inbounds double, ptr %3, i64 %69
  %75 = load <2 x double>, ptr %74, align 8, !tbaa !5, !alias.scope !14
  %76 = getelementptr inbounds double, ptr %74, i64 2
  %77 = load <2 x double>, ptr %76, align 8, !tbaa !5, !alias.scope !14
  %78 = fadd <2 x double> %71, %75
  %79 = fadd <2 x double> %73, %77
  %80 = or i64 %68, 2
  %81 = getelementptr inbounds double, ptr %3, i64 %80
  %82 = load <2 x double>, ptr %81, align 8, !tbaa !5, !alias.scope !14
  %83 = getelementptr inbounds double, ptr %81, i64 2
  %84 = load <2 x double>, ptr %83, align 8, !tbaa !5, !alias.scope !14
  %85 = fadd <2 x double> %78, %82
  %86 = fadd <2 x double> %79, %84
  %87 = fmul <2 x double> %85, <double 3.333300e-01, double 3.333300e-01>
  %88 = fmul <2 x double> %86, <double 3.333300e-01, double 3.333300e-01>
  %89 = getelementptr inbounds double, ptr %4, i64 %69
  store <2 x double> %87, ptr %89, align 8, !tbaa !5, !alias.scope !17, !noalias !14
  %90 = getelementptr inbounds double, ptr %89, i64 2
  store <2 x double> %88, ptr %90, align 8, !tbaa !5, !alias.scope !17, !noalias !14
  %91 = add nuw i64 %68, 4
  %92 = icmp eq i64 %91, 1996
  br i1 %92, label %93, label %67, !llvm.loop !19

93:                                               ; preds = %67, %65
  %94 = phi i64 [ 1, %65 ], [ 1997, %67 ]
  br label %95

95:                                               ; preds = %95, %93
  %96 = phi i64 [ %94, %93 ], [ %114, %95 ]
  %97 = add nsw i64 %96, -1
  %98 = getelementptr inbounds double, ptr %3, i64 %97
  %99 = load double, ptr %98, align 8, !tbaa !5
  %100 = getelementptr inbounds double, ptr %3, i64 %96
  %101 = load double, ptr %100, align 8, !tbaa !5
  %102 = fadd double %99, %101
  %103 = add nuw nsw i64 %96, 1
  %104 = getelementptr inbounds double, ptr %3, i64 %103
  %105 = load double, ptr %104, align 8, !tbaa !5
  %106 = fadd double %102, %105
  %107 = fmul double %106, 3.333300e-01
  %108 = getelementptr inbounds double, ptr %4, i64 %96
  store double %107, ptr %108, align 8, !tbaa !5
  %109 = getelementptr inbounds double, ptr %3, i64 %96
  %110 = load double, ptr %109, align 8, !tbaa !5
  %111 = getelementptr inbounds double, ptr %3, i64 %103
  %112 = load double, ptr %111, align 8, !tbaa !5
  %113 = fadd double %110, %112
  %114 = add nuw nsw i64 %96, 2
  %115 = getelementptr inbounds double, ptr %3, i64 %114
  %116 = load double, ptr %115, align 8, !tbaa !5
  %117 = fadd double %113, %116
  %118 = fmul double %117, 3.333300e-01
  %119 = getelementptr inbounds double, ptr %4, i64 %103
  store double %118, ptr %119, align 8, !tbaa !5
  %120 = icmp eq i64 %114, 1999
  br i1 %120, label %121, label %95, !llvm.loop !20

121:                                              ; preds = %95
  br i1 %64, label %148, label %122

122:                                              ; preds = %121, %122
  %123 = phi i64 [ %146, %122 ], [ 0, %121 ]
  %124 = or i64 %123, 1
  %125 = getelementptr inbounds double, ptr %4, i64 %123
  %126 = load <2 x double>, ptr %125, align 8, !tbaa !5, !alias.scope !21
  %127 = getelementptr inbounds double, ptr %125, i64 2
  %128 = load <2 x double>, ptr %127, align 8, !tbaa !5, !alias.scope !21
  %129 = getelementptr inbounds double, ptr %4, i64 %124
  %130 = load <2 x double>, ptr %129, align 8, !tbaa !5, !alias.scope !21
  %131 = getelementptr inbounds double, ptr %129, i64 2
  %132 = load <2 x double>, ptr %131, align 8, !tbaa !5, !alias.scope !21
  %133 = fadd <2 x double> %126, %130
  %134 = fadd <2 x double> %128, %132
  %135 = or i64 %123, 2
  %136 = getelementptr inbounds double, ptr %4, i64 %135
  %137 = load <2 x double>, ptr %136, align 8, !tbaa !5, !alias.scope !21
  %138 = getelementptr inbounds double, ptr %136, i64 2
  %139 = load <2 x double>, ptr %138, align 8, !tbaa !5, !alias.scope !21
  %140 = fadd <2 x double> %133, %137
  %141 = fadd <2 x double> %134, %139
  %142 = fmul <2 x double> %140, <double 3.333300e-01, double 3.333300e-01>
  %143 = fmul <2 x double> %141, <double 3.333300e-01, double 3.333300e-01>
  %144 = getelementptr inbounds double, ptr %3, i64 %124
  store <2 x double> %142, ptr %144, align 8, !tbaa !5, !alias.scope !24, !noalias !21
  %145 = getelementptr inbounds double, ptr %144, i64 2
  store <2 x double> %143, ptr %145, align 8, !tbaa !5, !alias.scope !24, !noalias !21
  %146 = add nuw i64 %123, 4
  %147 = icmp eq i64 %146, 1996
  br i1 %147, label %148, label %122, !llvm.loop !26

148:                                              ; preds = %122, %121
  %149 = phi i64 [ 1, %121 ], [ 1997, %122 ]
  br label %150

150:                                              ; preds = %150, %148
  %151 = phi i64 [ %149, %148 ], [ %169, %150 ]
  %152 = add nsw i64 %151, -1
  %153 = getelementptr inbounds double, ptr %4, i64 %152
  %154 = load double, ptr %153, align 8, !tbaa !5
  %155 = getelementptr inbounds double, ptr %4, i64 %151
  %156 = load double, ptr %155, align 8, !tbaa !5
  %157 = fadd double %154, %156
  %158 = add nuw nsw i64 %151, 1
  %159 = getelementptr inbounds double, ptr %4, i64 %158
  %160 = load double, ptr %159, align 8, !tbaa !5
  %161 = fadd double %157, %160
  %162 = fmul double %161, 3.333300e-01
  %163 = getelementptr inbounds double, ptr %3, i64 %151
  store double %162, ptr %163, align 8, !tbaa !5
  %164 = getelementptr inbounds double, ptr %4, i64 %151
  %165 = load double, ptr %164, align 8, !tbaa !5
  %166 = getelementptr inbounds double, ptr %4, i64 %158
  %167 = load double, ptr %166, align 8, !tbaa !5
  %168 = fadd double %165, %167
  %169 = add nuw nsw i64 %151, 2
  %170 = getelementptr inbounds double, ptr %4, i64 %169
  %171 = load double, ptr %170, align 8, !tbaa !5
  %172 = fadd double %168, %171
  %173 = fmul double %172, 3.333300e-01
  %174 = getelementptr inbounds double, ptr %3, i64 %158
  store double %173, ptr %174, align 8, !tbaa !5
  %175 = icmp eq i64 %169, 1999
  br i1 %175, label %176, label %150, !llvm.loop !27

176:                                              ; preds = %150
  %177 = add nuw nsw i32 %66, 1
  %178 = icmp eq i32 %177, 500
  br i1 %178, label %179, label %65, !llvm.loop !28

179:                                              ; preds = %176
  tail call void (...) @polybench_timer_stop() #5
  tail call void (...) @polybench_timer_print() #5
  %180 = icmp sgt i32 %0, 42
  br i1 %180, label %181, label %210

181:                                              ; preds = %179
  %182 = load ptr, ptr %1, align 8, !tbaa !29
  %183 = load i8, ptr %182, align 1
  %184 = icmp eq i8 %183, 0
  br i1 %184, label %185, label %210

185:                                              ; preds = %181
  %186 = load ptr, ptr @stderr, align 8, !tbaa !29
  %187 = tail call i64 @fwrite(ptr nonnull @.str.1, i64 22, i64 1, ptr %186) #6
  %188 = load ptr, ptr @stderr, align 8, !tbaa !29
  %189 = tail call i32 (ptr, ptr, ...) @fprintf(ptr noundef %188, ptr noundef nonnull @.str.2, ptr noundef nonnull @.str.3) #6
  br label %190

190:                                              ; preds = %198, %185
  %191 = phi i64 [ 0, %185 ], [ %203, %198 ]
  %192 = trunc i64 %191 to i16
  %193 = urem i16 %192, 20
  %194 = icmp eq i16 %193, 0
  br i1 %194, label %195, label %198

195:                                              ; preds = %190
  %196 = load ptr, ptr @stderr, align 8, !tbaa !29
  %197 = tail call i32 @fputc(i32 10, ptr %196)
  br label %198

198:                                              ; preds = %195, %190
  %199 = load ptr, ptr @stderr, align 8, !tbaa !29
  %200 = getelementptr inbounds double, ptr %3, i64 %191
  %201 = load double, ptr %200, align 8, !tbaa !5
  %202 = tail call i32 (ptr, ptr, ...) @fprintf(ptr noundef %199, ptr noundef nonnull @.str.5, double noundef %201) #6
  %203 = add nuw nsw i64 %191, 1
  %204 = icmp eq i64 %203, 2000
  br i1 %204, label %205, label %190, !llvm.loop !31

205:                                              ; preds = %198
  %206 = load ptr, ptr @stderr, align 8, !tbaa !29
  %207 = tail call i32 (ptr, ptr, ...) @fprintf(ptr noundef %206, ptr noundef nonnull @.str.6, ptr noundef nonnull @.str.3) #6
  %208 = load ptr, ptr @stderr, align 8, !tbaa !29
  %209 = tail call i64 @fwrite(ptr nonnull @.str.7, i64 22, i64 1, ptr %208) #6
  br label %210

210:                                              ; preds = %205, %181, %179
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
!14 = !{!15}
!15 = distinct !{!15, !16}
!16 = distinct !{!16, !"LVerDomain"}
!17 = !{!18}
!18 = distinct !{!18, !16}
!19 = distinct !{!19, !10, !11, !12}
!20 = distinct !{!20, !10, !11}
!21 = !{!22}
!22 = distinct !{!22, !23}
!23 = distinct !{!23, !"LVerDomain"}
!24 = !{!25}
!25 = distinct !{!25, !23}
!26 = distinct !{!26, !10, !11, !12}
!27 = distinct !{!27, !10, !11}
!28 = distinct !{!28, !10}
!29 = !{!30, !30, i64 0}
!30 = !{!"any pointer", !7, i64 0}
!31 = distinct !{!31, !10}
