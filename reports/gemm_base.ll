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
  br label %6

6:                                                ; preds = %2, %23
  %7 = phi i64 [ 0, %2 ], [ %24, %23 ]
  %8 = insertelement <2 x i64> poison, i64 %7, i64 0
  %9 = shufflevector <2 x i64> %8, <2 x i64> poison, <2 x i32> zeroinitializer
  br label %10

10:                                               ; preds = %10, %6
  %11 = phi i64 [ 0, %6 ], [ %20, %10 ]
  %12 = phi <2 x i64> [ <i64 0, i64 1>, %6 ], [ %21, %10 ]
  %13 = mul nuw nsw <2 x i64> %12, %9
  %14 = trunc <2 x i64> %13 to <2 x i32>
  %15 = add <2 x i32> %14, <i32 1, i32 1>
  %16 = urem <2 x i32> %15, <i32 1000, i32 1000>
  %17 = sitofp <2 x i32> %16 to <2 x double>
  %18 = fdiv <2 x double> %17, <double 1.000000e+03, double 1.000000e+03>
  %19 = getelementptr inbounds [1100 x double], ptr %3, i64 %7, i64 %11
  store <2 x double> %18, ptr %19, align 8, !tbaa !5
  %20 = add nuw i64 %11, 2
  %21 = add <2 x i64> %12, <i64 2, i64 2>
  %22 = icmp eq i64 %20, 1100
  br i1 %22, label %23, label %10, !llvm.loop !9

23:                                               ; preds = %10
  %24 = add nuw nsw i64 %7, 1
  %25 = icmp eq i64 %24, 1000
  br i1 %25, label %26, label %6, !llvm.loop !13

26:                                               ; preds = %23, %43
  %27 = phi i64 [ %44, %43 ], [ 0, %23 ]
  %28 = insertelement <2 x i64> poison, i64 %27, i64 0
  %29 = shufflevector <2 x i64> %28, <2 x i64> poison, <2 x i32> zeroinitializer
  br label %30

30:                                               ; preds = %30, %26
  %31 = phi i64 [ 0, %26 ], [ %40, %30 ]
  %32 = phi <2 x i64> [ <i64 0, i64 1>, %26 ], [ %41, %30 ]
  %33 = add nuw nsw <2 x i64> %32, <i64 1, i64 1>
  %34 = mul nuw nsw <2 x i64> %33, %29
  %35 = trunc <2 x i64> %34 to <2 x i32>
  %36 = urem <2 x i32> %35, <i32 1200, i32 1200>
  %37 = sitofp <2 x i32> %36 to <2 x double>
  %38 = fdiv <2 x double> %37, <double 1.200000e+03, double 1.200000e+03>
  %39 = getelementptr inbounds [1200 x double], ptr %4, i64 %27, i64 %31
  store <2 x double> %38, ptr %39, align 8, !tbaa !5
  %40 = add nuw i64 %31, 2
  %41 = add <2 x i64> %32, <i64 2, i64 2>
  %42 = icmp eq i64 %40, 1200
  br i1 %42, label %43, label %30, !llvm.loop !14

43:                                               ; preds = %30
  %44 = add nuw nsw i64 %27, 1
  %45 = icmp eq i64 %44, 1000
  br i1 %45, label %46, label %26, !llvm.loop !15

46:                                               ; preds = %43, %63
  %47 = phi i64 [ %64, %63 ], [ 0, %43 ]
  %48 = insertelement <2 x i64> poison, i64 %47, i64 0
  %49 = shufflevector <2 x i64> %48, <2 x i64> poison, <2 x i32> zeroinitializer
  br label %50

50:                                               ; preds = %50, %46
  %51 = phi i64 [ 0, %46 ], [ %60, %50 ]
  %52 = phi <2 x i64> [ <i64 0, i64 1>, %46 ], [ %61, %50 ]
  %53 = add nuw nsw <2 x i64> %52, <i64 2, i64 2>
  %54 = mul nuw nsw <2 x i64> %53, %49
  %55 = trunc <2 x i64> %54 to <2 x i32>
  %56 = urem <2 x i32> %55, <i32 1100, i32 1100>
  %57 = sitofp <2 x i32> %56 to <2 x double>
  %58 = fdiv <2 x double> %57, <double 1.100000e+03, double 1.100000e+03>
  %59 = getelementptr inbounds [1100 x double], ptr %5, i64 %47, i64 %51
  store <2 x double> %58, ptr %59, align 8, !tbaa !5
  %60 = add nuw i64 %51, 2
  %61 = add <2 x i64> %52, <i64 2, i64 2>
  %62 = icmp eq i64 %60, 1100
  br i1 %62, label %63, label %50, !llvm.loop !16

63:                                               ; preds = %50
  %64 = add nuw nsw i64 %47, 1
  %65 = icmp eq i64 %64, 1200
  br i1 %65, label %66, label %46, !llvm.loop !17

66:                                               ; preds = %63
  tail call void (...) @polybench_timer_start() #7
  br label %67

67:                                               ; preds = %154, %66
  %68 = phi i64 [ 0, %66 ], [ %155, %154 ]
  %69 = mul nuw nsw i64 %68, 8800
  %70 = getelementptr i8, ptr %3, i64 %69
  %71 = add nuw i64 %69, 8800
  %72 = getelementptr i8, ptr %3, i64 %71
  %73 = mul nuw nsw i64 %68, 9600
  %74 = or i64 %73, 8
  br label %75

75:                                               ; preds = %85, %67
  %76 = phi i64 [ 0, %67 ], [ %92, %85 ]
  %77 = getelementptr inbounds [1100 x double], ptr %3, i64 %68, i64 %76
  %78 = load <2 x double>, ptr %77, align 8, !tbaa !5
  %79 = getelementptr inbounds double, ptr %77, i64 2
  %80 = load <2 x double>, ptr %79, align 8, !tbaa !5
  %81 = fmul <2 x double> %78, <double 1.200000e+00, double 1.200000e+00>
  %82 = fmul <2 x double> %80, <double 1.200000e+00, double 1.200000e+00>
  store <2 x double> %81, ptr %77, align 8, !tbaa !5
  store <2 x double> %82, ptr %79, align 8, !tbaa !5
  %83 = or i64 %76, 4
  %84 = icmp eq i64 %83, 1100
  br i1 %84, label %93, label %85, !llvm.loop !18

85:                                               ; preds = %75
  %86 = getelementptr inbounds [1100 x double], ptr %3, i64 %68, i64 %83
  %87 = load <2 x double>, ptr %86, align 8, !tbaa !5
  %88 = getelementptr inbounds double, ptr %86, i64 2
  %89 = load <2 x double>, ptr %88, align 8, !tbaa !5
  %90 = fmul <2 x double> %87, <double 1.200000e+00, double 1.200000e+00>
  %91 = fmul <2 x double> %89, <double 1.200000e+00, double 1.200000e+00>
  store <2 x double> %90, ptr %86, align 8, !tbaa !5
  store <2 x double> %91, ptr %88, align 8, !tbaa !5
  %92 = add nuw nsw i64 %76, 8
  br label %75

93:                                               ; preds = %75, %151
  %94 = phi i64 [ %152, %151 ], [ 0, %75 ]
  %95 = getelementptr inbounds [1200 x double], ptr %4, i64 %68, i64 %94
  %96 = mul nuw nsw i64 %94, 8800
  %97 = add nuw i64 %96, 8800
  %98 = getelementptr i8, ptr %5, i64 %97
  %99 = getelementptr i8, ptr %5, i64 %96
  %100 = shl nuw nsw i64 %94, 3
  %101 = add nuw i64 %74, %100
  %102 = getelementptr i8, ptr %4, i64 %101
  %103 = add nuw i64 %73, %100
  %104 = getelementptr i8, ptr %4, i64 %103
  %105 = icmp ult ptr %70, %102
  %106 = icmp ult ptr %104, %72
  %107 = and i1 %105, %106
  %108 = icmp ult ptr %70, %98
  %109 = icmp ult ptr %99, %72
  %110 = and i1 %108, %109
  %111 = or i1 %107, %110
  br i1 %111, label %132, label %112

112:                                              ; preds = %93
  %113 = load double, ptr %95, align 8, !tbaa !5, !alias.scope !19
  %114 = insertelement <2 x double> poison, double %113, i64 0
  %115 = shufflevector <2 x double> %114, <2 x double> poison, <2 x i32> zeroinitializer
  %116 = fmul <2 x double> %115, <double 1.500000e+00, double 1.500000e+00>
  %117 = fmul <2 x double> %115, <double 1.500000e+00, double 1.500000e+00>
  br label %118

118:                                              ; preds = %112, %118
  %119 = phi i64 [ %130, %118 ], [ 0, %112 ]
  %120 = getelementptr inbounds [1100 x double], ptr %5, i64 %94, i64 %119
  %121 = load <2 x double>, ptr %120, align 8, !tbaa !5, !alias.scope !22
  %122 = getelementptr inbounds double, ptr %120, i64 2
  %123 = load <2 x double>, ptr %122, align 8, !tbaa !5, !alias.scope !22
  %124 = getelementptr inbounds [1100 x double], ptr %3, i64 %68, i64 %119
  %125 = load <2 x double>, ptr %124, align 8, !tbaa !5, !alias.scope !24, !noalias !26
  %126 = getelementptr inbounds double, ptr %124, i64 2
  %127 = load <2 x double>, ptr %126, align 8, !tbaa !5, !alias.scope !24, !noalias !26
  %128 = tail call <2 x double> @llvm.fmuladd.v2f64(<2 x double> %116, <2 x double> %121, <2 x double> %125)
  %129 = tail call <2 x double> @llvm.fmuladd.v2f64(<2 x double> %117, <2 x double> %123, <2 x double> %127)
  store <2 x double> %128, ptr %124, align 8, !tbaa !5, !alias.scope !24, !noalias !26
  store <2 x double> %129, ptr %126, align 8, !tbaa !5, !alias.scope !24, !noalias !26
  %130 = add nuw i64 %119, 4
  %131 = icmp eq i64 %130, 1100
  br i1 %131, label %151, label %118, !llvm.loop !27

132:                                              ; preds = %93, %132
  %133 = phi i64 [ %149, %132 ], [ 0, %93 ]
  %134 = load double, ptr %95, align 8, !tbaa !5
  %135 = fmul double %134, 1.500000e+00
  %136 = getelementptr inbounds [1100 x double], ptr %5, i64 %94, i64 %133
  %137 = load double, ptr %136, align 8, !tbaa !5
  %138 = getelementptr inbounds [1100 x double], ptr %3, i64 %68, i64 %133
  %139 = load double, ptr %138, align 8, !tbaa !5
  %140 = tail call double @llvm.fmuladd.f64(double %135, double %137, double %139)
  store double %140, ptr %138, align 8, !tbaa !5
  %141 = or i64 %133, 1
  %142 = load double, ptr %95, align 8, !tbaa !5
  %143 = fmul double %142, 1.500000e+00
  %144 = getelementptr inbounds [1100 x double], ptr %5, i64 %94, i64 %141
  %145 = load double, ptr %144, align 8, !tbaa !5
  %146 = getelementptr inbounds [1100 x double], ptr %3, i64 %68, i64 %141
  %147 = load double, ptr %146, align 8, !tbaa !5
  %148 = tail call double @llvm.fmuladd.f64(double %143, double %145, double %147)
  store double %148, ptr %146, align 8, !tbaa !5
  %149 = add nuw nsw i64 %133, 2
  %150 = icmp eq i64 %149, 1100
  br i1 %150, label %151, label %132, !llvm.loop !28

151:                                              ; preds = %118, %132
  %152 = add nuw nsw i64 %94, 1
  %153 = icmp eq i64 %152, 1200
  br i1 %153, label %154, label %93, !llvm.loop !29

154:                                              ; preds = %151
  %155 = add nuw nsw i64 %68, 1
  %156 = icmp eq i64 %155, 1000
  br i1 %156, label %157, label %67, !llvm.loop !30

157:                                              ; preds = %154
  tail call void (...) @polybench_timer_stop() #7
  tail call void (...) @polybench_timer_print() #7
  %158 = icmp sgt i32 %0, 42
  br i1 %158, label %159, label %195

159:                                              ; preds = %157
  %160 = load ptr, ptr %1, align 8, !tbaa !31
  %161 = load i8, ptr %160, align 1
  %162 = icmp eq i8 %161, 0
  br i1 %162, label %163, label %195

163:                                              ; preds = %159
  %164 = load ptr, ptr @stderr, align 8, !tbaa !31
  %165 = tail call i64 @fwrite(ptr nonnull @.str.1, i64 22, i64 1, ptr %164) #8
  %166 = load ptr, ptr @stderr, align 8, !tbaa !31
  %167 = tail call i32 (ptr, ptr, ...) @fprintf(ptr noundef %166, ptr noundef nonnull @.str.2, ptr noundef nonnull @.str.3) #8
  br label %168

168:                                              ; preds = %187, %163
  %169 = phi i64 [ 0, %163 ], [ %188, %187 ]
  %170 = mul nuw nsw i64 %169, 1000
  br label %171

171:                                              ; preds = %180, %168
  %172 = phi i64 [ 0, %168 ], [ %185, %180 ]
  %173 = add nuw nsw i64 %172, %170
  %174 = trunc i64 %173 to i32
  %175 = urem i32 %174, 20
  %176 = icmp eq i32 %175, 0
  br i1 %176, label %177, label %180

177:                                              ; preds = %171
  %178 = load ptr, ptr @stderr, align 8, !tbaa !31
  %179 = tail call i32 @fputc(i32 10, ptr %178)
  br label %180

180:                                              ; preds = %177, %171
  %181 = load ptr, ptr @stderr, align 8, !tbaa !31
  %182 = getelementptr inbounds [1100 x double], ptr %3, i64 %169, i64 %172
  %183 = load double, ptr %182, align 8, !tbaa !5
  %184 = tail call i32 (ptr, ptr, ...) @fprintf(ptr noundef %181, ptr noundef nonnull @.str.5, double noundef %183) #8
  %185 = add nuw nsw i64 %172, 1
  %186 = icmp eq i64 %185, 1100
  br i1 %186, label %187, label %171, !llvm.loop !33

187:                                              ; preds = %180
  %188 = add nuw nsw i64 %169, 1
  %189 = icmp eq i64 %188, 1000
  br i1 %189, label %190, label %168, !llvm.loop !34

190:                                              ; preds = %187
  %191 = load ptr, ptr @stderr, align 8, !tbaa !31
  %192 = tail call i32 (ptr, ptr, ...) @fprintf(ptr noundef %191, ptr noundef nonnull @.str.6, ptr noundef nonnull @.str.3) #8
  %193 = load ptr, ptr @stderr, align 8, !tbaa !31
  %194 = tail call i64 @fwrite(ptr nonnull @.str.7, i64 22, i64 1, ptr %193) #8
  br label %195

195:                                              ; preds = %190, %159, %157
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
