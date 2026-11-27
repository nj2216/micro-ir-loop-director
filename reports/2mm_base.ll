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
  br label %8

8:                                                ; preds = %2, %25
  %9 = phi i64 [ 0, %2 ], [ %26, %25 ]
  %10 = insertelement <2 x i64> poison, i64 %9, i64 0
  %11 = shufflevector <2 x i64> %10, <2 x i64> poison, <2 x i32> zeroinitializer
  br label %12

12:                                               ; preds = %12, %8
  %13 = phi i64 [ 0, %8 ], [ %22, %12 ]
  %14 = phi <2 x i64> [ <i64 0, i64 1>, %8 ], [ %23, %12 ]
  %15 = mul nuw nsw <2 x i64> %14, %11
  %16 = trunc <2 x i64> %15 to <2 x i32>
  %17 = add <2 x i32> %16, <i32 1, i32 1>
  %18 = urem <2 x i32> %17, <i32 800, i32 800>
  %19 = sitofp <2 x i32> %18 to <2 x double>
  %20 = fdiv <2 x double> %19, <double 8.000000e+02, double 8.000000e+02>
  %21 = getelementptr inbounds [1100 x double], ptr %4, i64 %9, i64 %13
  store <2 x double> %20, ptr %21, align 8, !tbaa !5
  %22 = add nuw i64 %13, 2
  %23 = add <2 x i64> %14, <i64 2, i64 2>
  %24 = icmp eq i64 %22, 1100
  br i1 %24, label %25, label %12, !llvm.loop !9

25:                                               ; preds = %12
  %26 = add nuw nsw i64 %9, 1
  %27 = icmp eq i64 %26, 800
  br i1 %27, label %28, label %8, !llvm.loop !13

28:                                               ; preds = %25, %45
  %29 = phi i64 [ %46, %45 ], [ 0, %25 ]
  %30 = insertelement <2 x i64> poison, i64 %29, i64 0
  %31 = shufflevector <2 x i64> %30, <2 x i64> poison, <2 x i32> zeroinitializer
  br label %32

32:                                               ; preds = %32, %28
  %33 = phi i64 [ 0, %28 ], [ %42, %32 ]
  %34 = phi <2 x i64> [ <i64 0, i64 1>, %28 ], [ %43, %32 ]
  %35 = add nuw nsw <2 x i64> %34, <i64 1, i64 1>
  %36 = mul nuw nsw <2 x i64> %35, %31
  %37 = trunc <2 x i64> %36 to <2 x i32>
  %38 = urem <2 x i32> %37, <i32 900, i32 900>
  %39 = sitofp <2 x i32> %38 to <2 x double>
  %40 = fdiv <2 x double> %39, <double 9.000000e+02, double 9.000000e+02>
  %41 = getelementptr inbounds [900 x double], ptr %5, i64 %29, i64 %33
  store <2 x double> %40, ptr %41, align 8, !tbaa !5
  %42 = add nuw i64 %33, 2
  %43 = add <2 x i64> %34, <i64 2, i64 2>
  %44 = icmp eq i64 %42, 900
  br i1 %44, label %45, label %32, !llvm.loop !14

45:                                               ; preds = %32
  %46 = add nuw nsw i64 %29, 1
  %47 = icmp eq i64 %46, 1100
  br i1 %47, label %48, label %28, !llvm.loop !15

48:                                               ; preds = %45, %66
  %49 = phi i64 [ %67, %66 ], [ 0, %45 ]
  %50 = insertelement <2 x i64> poison, i64 %49, i64 0
  %51 = shufflevector <2 x i64> %50, <2 x i64> poison, <2 x i32> zeroinitializer
  br label %52

52:                                               ; preds = %52, %48
  %53 = phi i64 [ 0, %48 ], [ %63, %52 ]
  %54 = phi <2 x i64> [ <i64 0, i64 1>, %48 ], [ %64, %52 ]
  %55 = add nuw nsw <2 x i64> %54, <i64 3, i64 3>
  %56 = mul nuw nsw <2 x i64> %55, %51
  %57 = trunc <2 x i64> %56 to <2 x i32>
  %58 = add <2 x i32> %57, <i32 1, i32 1>
  %59 = urem <2 x i32> %58, <i32 1200, i32 1200>
  %60 = sitofp <2 x i32> %59 to <2 x double>
  %61 = fdiv <2 x double> %60, <double 1.200000e+03, double 1.200000e+03>
  %62 = getelementptr inbounds [1200 x double], ptr %6, i64 %49, i64 %53
  store <2 x double> %61, ptr %62, align 8, !tbaa !5
  %63 = add nuw i64 %53, 2
  %64 = add <2 x i64> %54, <i64 2, i64 2>
  %65 = icmp eq i64 %63, 1200
  br i1 %65, label %66, label %52, !llvm.loop !16

66:                                               ; preds = %52
  %67 = add nuw nsw i64 %49, 1
  %68 = icmp eq i64 %67, 900
  br i1 %68, label %69, label %48, !llvm.loop !17

69:                                               ; preds = %66, %86
  %70 = phi i64 [ %87, %86 ], [ 0, %66 ]
  %71 = insertelement <2 x i64> poison, i64 %70, i64 0
  %72 = shufflevector <2 x i64> %71, <2 x i64> poison, <2 x i32> zeroinitializer
  br label %73

73:                                               ; preds = %73, %69
  %74 = phi i64 [ 0, %69 ], [ %83, %73 ]
  %75 = phi <2 x i64> [ <i64 0, i64 1>, %69 ], [ %84, %73 ]
  %76 = add nuw nsw <2 x i64> %75, <i64 2, i64 2>
  %77 = mul nuw nsw <2 x i64> %76, %72
  %78 = trunc <2 x i64> %77 to <2 x i32>
  %79 = urem <2 x i32> %78, <i32 1100, i32 1100>
  %80 = sitofp <2 x i32> %79 to <2 x double>
  %81 = fdiv <2 x double> %80, <double 1.100000e+03, double 1.100000e+03>
  %82 = getelementptr inbounds [1200 x double], ptr %7, i64 %70, i64 %74
  store <2 x double> %81, ptr %82, align 8, !tbaa !5
  %83 = add nuw i64 %74, 2
  %84 = add <2 x i64> %75, <i64 2, i64 2>
  %85 = icmp eq i64 %83, 1200
  br i1 %85, label %86, label %73, !llvm.loop !18

86:                                               ; preds = %73
  %87 = add nuw nsw i64 %70, 1
  %88 = icmp eq i64 %87, 800
  br i1 %88, label %89, label %69, !llvm.loop !19

89:                                               ; preds = %86
  tail call void (...) @polybench_timer_start() #6
  br label %90

90:                                               ; preds = %116, %89
  %91 = phi i64 [ 0, %89 ], [ %117, %116 ]
  br label %92

92:                                               ; preds = %113, %90
  %93 = phi i64 [ 0, %90 ], [ %114, %113 ]
  %94 = getelementptr inbounds [900 x double], ptr %3, i64 %91, i64 %93
  store double 0.000000e+00, ptr %94, align 8, !tbaa !5
  br label %95

95:                                               ; preds = %95, %92
  %96 = phi i64 [ 0, %92 ], [ %111, %95 ]
  %97 = phi double [ 0.000000e+00, %92 ], [ %110, %95 ]
  %98 = getelementptr inbounds [1100 x double], ptr %4, i64 %91, i64 %96
  %99 = load double, ptr %98, align 8, !tbaa !5
  %100 = fmul double %99, 1.500000e+00
  %101 = getelementptr inbounds [900 x double], ptr %5, i64 %96, i64 %93
  %102 = load double, ptr %101, align 8, !tbaa !5
  %103 = tail call double @llvm.fmuladd.f64(double %100, double %102, double %97)
  store double %103, ptr %94, align 8, !tbaa !5
  %104 = or i64 %96, 1
  %105 = getelementptr inbounds [1100 x double], ptr %4, i64 %91, i64 %104
  %106 = load double, ptr %105, align 8, !tbaa !5
  %107 = fmul double %106, 1.500000e+00
  %108 = getelementptr inbounds [900 x double], ptr %5, i64 %104, i64 %93
  %109 = load double, ptr %108, align 8, !tbaa !5
  %110 = tail call double @llvm.fmuladd.f64(double %107, double %109, double %103)
  store double %110, ptr %94, align 8, !tbaa !5
  %111 = add nuw nsw i64 %96, 2
  %112 = icmp eq i64 %111, 1100
  br i1 %112, label %113, label %95, !llvm.loop !20

113:                                              ; preds = %95
  %114 = add nuw nsw i64 %93, 1
  %115 = icmp eq i64 %114, 900
  br i1 %115, label %116, label %92, !llvm.loop !21

116:                                              ; preds = %113
  %117 = add nuw nsw i64 %91, 1
  %118 = icmp eq i64 %117, 800
  br i1 %118, label %119, label %90, !llvm.loop !22

119:                                              ; preds = %116, %145
  %120 = phi i64 [ %146, %145 ], [ 0, %116 ]
  br label %121

121:                                              ; preds = %142, %119
  %122 = phi i64 [ 0, %119 ], [ %143, %142 ]
  %123 = getelementptr inbounds [1200 x double], ptr %7, i64 %120, i64 %122
  %124 = load double, ptr %123, align 8, !tbaa !5
  %125 = fmul double %124, 1.200000e+00
  store double %125, ptr %123, align 8, !tbaa !5
  br label %126

126:                                              ; preds = %126, %121
  %127 = phi i64 [ 0, %121 ], [ %140, %126 ]
  %128 = phi double [ %125, %121 ], [ %139, %126 ]
  %129 = getelementptr inbounds [900 x double], ptr %3, i64 %120, i64 %127
  %130 = load double, ptr %129, align 8, !tbaa !5
  %131 = getelementptr inbounds [1200 x double], ptr %6, i64 %127, i64 %122
  %132 = load double, ptr %131, align 8, !tbaa !5
  %133 = tail call double @llvm.fmuladd.f64(double %130, double %132, double %128)
  store double %133, ptr %123, align 8, !tbaa !5
  %134 = or i64 %127, 1
  %135 = getelementptr inbounds [900 x double], ptr %3, i64 %120, i64 %134
  %136 = load double, ptr %135, align 8, !tbaa !5
  %137 = getelementptr inbounds [1200 x double], ptr %6, i64 %134, i64 %122
  %138 = load double, ptr %137, align 8, !tbaa !5
  %139 = tail call double @llvm.fmuladd.f64(double %136, double %138, double %133)
  store double %139, ptr %123, align 8, !tbaa !5
  %140 = add nuw nsw i64 %127, 2
  %141 = icmp eq i64 %140, 900
  br i1 %141, label %142, label %126, !llvm.loop !23

142:                                              ; preds = %126
  %143 = add nuw nsw i64 %122, 1
  %144 = icmp eq i64 %143, 1200
  br i1 %144, label %145, label %121, !llvm.loop !24

145:                                              ; preds = %142
  %146 = add nuw nsw i64 %120, 1
  %147 = icmp eq i64 %146, 800
  br i1 %147, label %148, label %119, !llvm.loop !25

148:                                              ; preds = %145
  tail call void (...) @polybench_timer_stop() #6
  tail call void (...) @polybench_timer_print() #6
  %149 = icmp sgt i32 %0, 42
  br i1 %149, label %150, label %186

150:                                              ; preds = %148
  %151 = load ptr, ptr %1, align 8, !tbaa !26
  %152 = load i8, ptr %151, align 1
  %153 = icmp eq i8 %152, 0
  br i1 %153, label %154, label %186

154:                                              ; preds = %150
  %155 = load ptr, ptr @stderr, align 8, !tbaa !26
  %156 = tail call i64 @fwrite(ptr nonnull @.str.1, i64 22, i64 1, ptr %155) #7
  %157 = load ptr, ptr @stderr, align 8, !tbaa !26
  %158 = tail call i32 (ptr, ptr, ...) @fprintf(ptr noundef %157, ptr noundef nonnull @.str.2, ptr noundef nonnull @.str.3) #7
  br label %159

159:                                              ; preds = %178, %154
  %160 = phi i64 [ 0, %154 ], [ %179, %178 ]
  %161 = mul nuw nsw i64 %160, 800
  br label %162

162:                                              ; preds = %171, %159
  %163 = phi i64 [ 0, %159 ], [ %176, %171 ]
  %164 = add nuw nsw i64 %163, %161
  %165 = trunc i64 %164 to i32
  %166 = urem i32 %165, 20
  %167 = icmp eq i32 %166, 0
  br i1 %167, label %168, label %171

168:                                              ; preds = %162
  %169 = load ptr, ptr @stderr, align 8, !tbaa !26
  %170 = tail call i32 @fputc(i32 10, ptr %169)
  br label %171

171:                                              ; preds = %168, %162
  %172 = load ptr, ptr @stderr, align 8, !tbaa !26
  %173 = getelementptr inbounds [1200 x double], ptr %7, i64 %160, i64 %163
  %174 = load double, ptr %173, align 8, !tbaa !5
  %175 = tail call i32 (ptr, ptr, ...) @fprintf(ptr noundef %172, ptr noundef nonnull @.str.5, double noundef %174) #7
  %176 = add nuw nsw i64 %163, 1
  %177 = icmp eq i64 %176, 1200
  br i1 %177, label %178, label %162, !llvm.loop !28

178:                                              ; preds = %171
  %179 = add nuw nsw i64 %160, 1
  %180 = icmp eq i64 %179, 800
  br i1 %180, label %181, label %159, !llvm.loop !29

181:                                              ; preds = %178
  %182 = load ptr, ptr @stderr, align 8, !tbaa !26
  %183 = tail call i32 (ptr, ptr, ...) @fprintf(ptr noundef %182, ptr noundef nonnull @.str.6, ptr noundef nonnull @.str.3) #7
  %184 = load ptr, ptr @stderr, align 8, !tbaa !26
  %185 = tail call i64 @fwrite(ptr nonnull @.str.7, i64 22, i64 1, ptr %184) #7
  br label %186

186:                                              ; preds = %181, %150, %148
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
