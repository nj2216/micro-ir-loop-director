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
  br label %7

7:                                                ; preds = %7, %2
  %8 = phi i64 [ 0, %2 ], [ %26, %7 ]
  %9 = phi <2 x i32> [ <i32 0, i32 1>, %2 ], [ %27, %7 ]
  %10 = sitofp <2 x i32> %9 to <2 x double>
  %11 = fdiv <2 x double> %10, <double 2.100000e+03, double 2.100000e+03>
  %12 = fadd <2 x double> %11, <double 1.000000e+00, double 1.000000e+00>
  %13 = getelementptr inbounds double, ptr %4, i64 %8
  store <2 x double> %12, ptr %13, align 8, !tbaa !5
  %14 = add nuw nsw i64 %8, 2
  %15 = add <2 x i32> %9, <i32 2, i32 2>
  %16 = sitofp <2 x i32> %15 to <2 x double>
  %17 = fdiv <2 x double> %16, <double 2.100000e+03, double 2.100000e+03>
  %18 = fadd <2 x double> %17, <double 1.000000e+00, double 1.000000e+00>
  %19 = getelementptr inbounds double, ptr %4, i64 %14
  store <2 x double> %18, ptr %19, align 8, !tbaa !5
  %20 = add nuw nsw i64 %8, 4
  %21 = add <2 x i32> %9, <i32 4, i32 4>
  %22 = sitofp <2 x i32> %21 to <2 x double>
  %23 = fdiv <2 x double> %22, <double 2.100000e+03, double 2.100000e+03>
  %24 = fadd <2 x double> %23, <double 1.000000e+00, double 1.000000e+00>
  %25 = getelementptr inbounds double, ptr %4, i64 %20
  store <2 x double> %24, ptr %25, align 8, !tbaa !5
  %26 = add nuw nsw i64 %8, 6
  %27 = add <2 x i32> %9, <i32 6, i32 6>
  %28 = icmp eq i64 %26, 2100
  br i1 %28, label %29, label %7, !llvm.loop !9

29:                                               ; preds = %7, %53
  %30 = phi i64 [ %54, %53 ], [ 0, %7 ]
  %31 = insertelement <2 x i64> poison, i64 %30, i64 0
  %32 = shufflevector <2 x i64> %31, <2 x i64> poison, <2 x i32> zeroinitializer
  br label %33

33:                                               ; preds = %33, %29
  %34 = phi i64 [ 0, %29 ], [ %50, %33 ]
  %35 = phi <2 x i64> [ <i64 0, i64 1>, %29 ], [ %51, %33 ]
  %36 = add nuw nsw <2 x i64> %35, %32
  %37 = trunc <2 x i64> %36 to <2 x i32>
  %38 = urem <2 x i32> %37, <i32 2100, i32 2100>
  %39 = sitofp <2 x i32> %38 to <2 x double>
  %40 = fdiv <2 x double> %39, <double 9.500000e+03, double 9.500000e+03>
  %41 = getelementptr inbounds [2100 x double], ptr %3, i64 %30, i64 %34
  store <2 x double> %40, ptr %41, align 8, !tbaa !5
  %42 = or i64 %34, 2
  %43 = add <2 x i64> %35, <i64 2, i64 2>
  %44 = add nuw nsw <2 x i64> %43, %32
  %45 = trunc <2 x i64> %44 to <2 x i32>
  %46 = urem <2 x i32> %45, <i32 2100, i32 2100>
  %47 = sitofp <2 x i32> %46 to <2 x double>
  %48 = fdiv <2 x double> %47, <double 9.500000e+03, double 9.500000e+03>
  %49 = getelementptr inbounds [2100 x double], ptr %3, i64 %30, i64 %42
  store <2 x double> %48, ptr %49, align 8, !tbaa !5
  %50 = add nuw nsw i64 %34, 4
  %51 = add <2 x i64> %35, <i64 4, i64 4>
  %52 = icmp eq i64 %50, 2100
  br i1 %52, label %53, label %33, !llvm.loop !13

53:                                               ; preds = %33
  %54 = add nuw nsw i64 %30, 1
  %55 = icmp eq i64 %54, 1900
  br i1 %55, label %56, label %29, !llvm.loop !14

56:                                               ; preds = %53
  tail call void (...) @polybench_timer_start() #8
  tail call void @llvm.memset.p0.i64(ptr noundef nonnull align 8 dereferenceable(16800) %5, i8 0, i64 16800, i1 false), !tbaa !5
  %57 = getelementptr i8, ptr %5, i64 16800
  br label %58

58:                                               ; preds = %134, %56
  %59 = phi i64 [ 0, %56 ], [ %135, %134 ]
  %60 = mul nuw nsw i64 %59, 16800
  %61 = getelementptr i8, ptr %3, i64 %60
  %62 = add nuw i64 %60, 16800
  %63 = getelementptr i8, ptr %3, i64 %62
  %64 = shl nuw nsw i64 %59, 3
  %65 = getelementptr i8, ptr %6, i64 %64
  %66 = add nuw i64 %64, 8
  %67 = getelementptr i8, ptr %6, i64 %66
  %68 = getelementptr inbounds double, ptr %6, i64 %59
  store double 0.000000e+00, ptr %68, align 8, !tbaa !5
  br label %69

69:                                               ; preds = %69, %58
  %70 = phi i64 [ 0, %58 ], [ %89, %69 ]
  %71 = phi double [ 0.000000e+00, %58 ], [ %88, %69 ]
  %72 = getelementptr inbounds [2100 x double], ptr %3, i64 %59, i64 %70
  %73 = load double, ptr %72, align 8, !tbaa !5
  %74 = getelementptr inbounds double, ptr %4, i64 %70
  %75 = load double, ptr %74, align 8, !tbaa !5
  %76 = tail call double @llvm.fmuladd.f64(double %73, double %75, double %71)
  store double %76, ptr %68, align 8, !tbaa !5
  %77 = add nuw nsw i64 %70, 1
  %78 = getelementptr inbounds [2100 x double], ptr %3, i64 %59, i64 %77
  %79 = load double, ptr %78, align 8, !tbaa !5
  %80 = getelementptr inbounds double, ptr %4, i64 %77
  %81 = load double, ptr %80, align 8, !tbaa !5
  %82 = tail call double @llvm.fmuladd.f64(double %79, double %81, double %76)
  store double %82, ptr %68, align 8, !tbaa !5
  %83 = add nuw nsw i64 %70, 2
  %84 = getelementptr inbounds [2100 x double], ptr %3, i64 %59, i64 %83
  %85 = load double, ptr %84, align 8, !tbaa !5
  %86 = getelementptr inbounds double, ptr %4, i64 %83
  %87 = load double, ptr %86, align 8, !tbaa !5
  %88 = tail call double @llvm.fmuladd.f64(double %85, double %87, double %82)
  store double %88, ptr %68, align 8, !tbaa !5
  %89 = add nuw nsw i64 %70, 3
  %90 = icmp eq i64 %89, 2100
  br i1 %90, label %91, label %69, !llvm.loop !15

91:                                               ; preds = %69
  %92 = icmp ult ptr %5, %63
  %93 = icmp ult ptr %61, %57
  %94 = and i1 %92, %93
  %95 = icmp ult ptr %5, %67
  %96 = icmp ult ptr %65, %57
  %97 = and i1 %95, %96
  %98 = or i1 %94, %97
  br i1 %98, label %117, label %99

99:                                               ; preds = %91
  %100 = load double, ptr %68, align 8, !tbaa !5, !alias.scope !16
  %101 = insertelement <2 x double> poison, double %100, i64 0
  %102 = shufflevector <2 x double> %101, <2 x double> poison, <2 x i32> zeroinitializer
  br label %103

103:                                              ; preds = %99, %103
  %104 = phi i64 [ %115, %103 ], [ 0, %99 ]
  %105 = getelementptr inbounds double, ptr %5, i64 %104
  %106 = load <2 x double>, ptr %105, align 8, !tbaa !5, !alias.scope !19, !noalias !21
  %107 = getelementptr inbounds double, ptr %105, i64 2
  %108 = load <2 x double>, ptr %107, align 8, !tbaa !5, !alias.scope !19, !noalias !21
  %109 = getelementptr inbounds [2100 x double], ptr %3, i64 %59, i64 %104
  %110 = load <2 x double>, ptr %109, align 8, !tbaa !5, !alias.scope !23
  %111 = getelementptr inbounds double, ptr %109, i64 2
  %112 = load <2 x double>, ptr %111, align 8, !tbaa !5, !alias.scope !23
  %113 = tail call <2 x double> @llvm.fmuladd.v2f64(<2 x double> %110, <2 x double> %102, <2 x double> %106)
  %114 = tail call <2 x double> @llvm.fmuladd.v2f64(<2 x double> %112, <2 x double> %102, <2 x double> %108)
  store <2 x double> %113, ptr %105, align 8, !tbaa !5, !alias.scope !19, !noalias !21
  store <2 x double> %114, ptr %107, align 8, !tbaa !5, !alias.scope !19, !noalias !21
  %115 = add nuw i64 %104, 4
  %116 = icmp eq i64 %115, 2100
  br i1 %116, label %134, label %103, !llvm.loop !24

117:                                              ; preds = %91, %117
  %118 = phi i64 [ %132, %117 ], [ 0, %91 ]
  %119 = getelementptr inbounds double, ptr %5, i64 %118
  %120 = load double, ptr %119, align 8, !tbaa !5
  %121 = getelementptr inbounds [2100 x double], ptr %3, i64 %59, i64 %118
  %122 = load double, ptr %121, align 8, !tbaa !5
  %123 = load double, ptr %68, align 8, !tbaa !5
  %124 = tail call double @llvm.fmuladd.f64(double %122, double %123, double %120)
  store double %124, ptr %119, align 8, !tbaa !5
  %125 = or i64 %118, 1
  %126 = getelementptr inbounds double, ptr %5, i64 %125
  %127 = load double, ptr %126, align 8, !tbaa !5
  %128 = getelementptr inbounds [2100 x double], ptr %3, i64 %59, i64 %125
  %129 = load double, ptr %128, align 8, !tbaa !5
  %130 = load double, ptr %68, align 8, !tbaa !5
  %131 = tail call double @llvm.fmuladd.f64(double %129, double %130, double %127)
  store double %131, ptr %126, align 8, !tbaa !5
  %132 = add nuw nsw i64 %118, 2
  %133 = icmp eq i64 %132, 2100
  br i1 %133, label %134, label %117, !llvm.loop !25

134:                                              ; preds = %103, %117
  %135 = add nuw nsw i64 %59, 1
  %136 = icmp eq i64 %135, 1900
  br i1 %136, label %137, label %58, !llvm.loop !26

137:                                              ; preds = %134
  tail call void (...) @polybench_timer_stop() #8
  tail call void (...) @polybench_timer_print() #8
  %138 = icmp sgt i32 %0, 42
  br i1 %138, label %139, label %168

139:                                              ; preds = %137
  %140 = load ptr, ptr %1, align 8, !tbaa !27
  %141 = load i8, ptr %140, align 1
  %142 = icmp eq i8 %141, 0
  br i1 %142, label %143, label %168

143:                                              ; preds = %139
  %144 = load ptr, ptr @stderr, align 8, !tbaa !27
  %145 = tail call i64 @fwrite(ptr nonnull @.str.1, i64 22, i64 1, ptr %144) #9
  %146 = load ptr, ptr @stderr, align 8, !tbaa !27
  %147 = tail call i32 (ptr, ptr, ...) @fprintf(ptr noundef %146, ptr noundef nonnull @.str.2, ptr noundef nonnull @.str.3) #9
  br label %148

148:                                              ; preds = %156, %143
  %149 = phi i64 [ 0, %143 ], [ %161, %156 ]
  %150 = trunc i64 %149 to i16
  %151 = urem i16 %150, 20
  %152 = icmp eq i16 %151, 0
  br i1 %152, label %153, label %156

153:                                              ; preds = %148
  %154 = load ptr, ptr @stderr, align 8, !tbaa !27
  %155 = tail call i32 @fputc(i32 10, ptr %154)
  br label %156

156:                                              ; preds = %153, %148
  %157 = load ptr, ptr @stderr, align 8, !tbaa !27
  %158 = getelementptr inbounds double, ptr %5, i64 %149
  %159 = load double, ptr %158, align 8, !tbaa !5
  %160 = tail call i32 (ptr, ptr, ...) @fprintf(ptr noundef %157, ptr noundef nonnull @.str.5, double noundef %159) #9
  %161 = add nuw nsw i64 %149, 1
  %162 = icmp eq i64 %161, 2100
  br i1 %162, label %163, label %148, !llvm.loop !29

163:                                              ; preds = %156
  %164 = load ptr, ptr @stderr, align 8, !tbaa !27
  %165 = tail call i32 (ptr, ptr, ...) @fprintf(ptr noundef %164, ptr noundef nonnull @.str.6, ptr noundef nonnull @.str.3) #9
  %166 = load ptr, ptr @stderr, align 8, !tbaa !27
  %167 = tail call i64 @fwrite(ptr nonnull @.str.7, i64 22, i64 1, ptr %166) #9
  br label %168

168:                                              ; preds = %163, %139, %137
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
!19 = !{!20}
!20 = distinct !{!20, !18}
!21 = !{!22, !17}
!22 = distinct !{!22, !18}
!23 = !{!22}
!24 = distinct !{!24, !10, !11, !12}
!25 = distinct !{!25, !10, !11}
!26 = distinct !{!26, !10}
!27 = !{!28, !28, i64 0}
!28 = !{!"any pointer", !7, i64 0}
!29 = distinct !{!29, !10}
