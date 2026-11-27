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
  br label %10

10:                                               ; preds = %2, %27
  %11 = phi i64 [ 0, %2 ], [ %28, %27 ]
  %12 = insertelement <2 x i64> poison, i64 %11, i64 0
  %13 = shufflevector <2 x i64> %12, <2 x i64> poison, <2 x i32> zeroinitializer
  br label %14

14:                                               ; preds = %14, %10
  %15 = phi i64 [ 0, %10 ], [ %24, %14 ]
  %16 = phi <2 x i64> [ <i64 0, i64 1>, %10 ], [ %25, %14 ]
  %17 = mul nuw nsw <2 x i64> %16, %13
  %18 = trunc <2 x i64> %17 to <2 x i32>
  %19 = add <2 x i32> %18, <i32 1, i32 1>
  %20 = urem <2 x i32> %19, <i32 800, i32 800>
  %21 = sitofp <2 x i32> %20 to <2 x double>
  %22 = fdiv <2 x double> %21, <double 4.000000e+03, double 4.000000e+03>
  %23 = getelementptr inbounds [1000 x double], ptr %4, i64 %11, i64 %15
  store <2 x double> %22, ptr %23, align 8, !tbaa !5
  %24 = add nuw i64 %15, 2
  %25 = add <2 x i64> %16, <i64 2, i64 2>
  %26 = icmp eq i64 %24, 1000
  br i1 %26, label %27, label %14, !llvm.loop !9

27:                                               ; preds = %14
  %28 = add nuw nsw i64 %11, 1
  %29 = icmp eq i64 %28, 800
  br i1 %29, label %30, label %10, !llvm.loop !13

30:                                               ; preds = %27, %48
  %31 = phi i64 [ %49, %48 ], [ 0, %27 ]
  %32 = insertelement <2 x i64> poison, i64 %31, i64 0
  %33 = shufflevector <2 x i64> %32, <2 x i64> poison, <2 x i32> zeroinitializer
  br label %34

34:                                               ; preds = %34, %30
  %35 = phi i64 [ 0, %30 ], [ %45, %34 ]
  %36 = phi <2 x i64> [ <i64 0, i64 1>, %30 ], [ %46, %34 ]
  %37 = add nuw nsw <2 x i64> %36, <i64 1, i64 1>
  %38 = mul nuw nsw <2 x i64> %37, %33
  %39 = trunc <2 x i64> %38 to <2 x i32>
  %40 = add <2 x i32> %39, <i32 2, i32 2>
  %41 = urem <2 x i32> %40, <i32 900, i32 900>
  %42 = sitofp <2 x i32> %41 to <2 x double>
  %43 = fdiv <2 x double> %42, <double 4.500000e+03, double 4.500000e+03>
  %44 = getelementptr inbounds [900 x double], ptr %5, i64 %31, i64 %35
  store <2 x double> %43, ptr %44, align 8, !tbaa !5
  %45 = add nuw i64 %35, 2
  %46 = add <2 x i64> %36, <i64 2, i64 2>
  %47 = icmp eq i64 %45, 900
  br i1 %47, label %48, label %34, !llvm.loop !14

48:                                               ; preds = %34
  %49 = add nuw nsw i64 %31, 1
  %50 = icmp eq i64 %49, 1000
  br i1 %50, label %51, label %30, !llvm.loop !15

51:                                               ; preds = %48, %68
  %52 = phi i64 [ %69, %68 ], [ 0, %48 ]
  %53 = insertelement <2 x i64> poison, i64 %52, i64 0
  %54 = shufflevector <2 x i64> %53, <2 x i64> poison, <2 x i32> zeroinitializer
  br label %55

55:                                               ; preds = %55, %51
  %56 = phi i64 [ 0, %51 ], [ %65, %55 ]
  %57 = phi <2 x i64> [ <i64 0, i64 1>, %51 ], [ %66, %55 ]
  %58 = add nuw nsw <2 x i64> %57, <i64 3, i64 3>
  %59 = mul nuw nsw <2 x i64> %58, %54
  %60 = trunc <2 x i64> %59 to <2 x i32>
  %61 = urem <2 x i32> %60, <i32 1100, i32 1100>
  %62 = sitofp <2 x i32> %61 to <2 x double>
  %63 = fdiv <2 x double> %62, <double 5.500000e+03, double 5.500000e+03>
  %64 = getelementptr inbounds [1200 x double], ptr %7, i64 %52, i64 %56
  store <2 x double> %63, ptr %64, align 8, !tbaa !5
  %65 = add nuw i64 %56, 2
  %66 = add <2 x i64> %57, <i64 2, i64 2>
  %67 = icmp eq i64 %65, 1200
  br i1 %67, label %68, label %55, !llvm.loop !16

68:                                               ; preds = %55
  %69 = add nuw nsw i64 %52, 1
  %70 = icmp eq i64 %69, 900
  br i1 %70, label %71, label %51, !llvm.loop !17

71:                                               ; preds = %68, %89
  %72 = phi i64 [ %90, %89 ], [ 0, %68 ]
  %73 = insertelement <2 x i64> poison, i64 %72, i64 0
  %74 = shufflevector <2 x i64> %73, <2 x i64> poison, <2 x i32> zeroinitializer
  br label %75

75:                                               ; preds = %75, %71
  %76 = phi i64 [ 0, %71 ], [ %86, %75 ]
  %77 = phi <2 x i64> [ <i64 0, i64 1>, %71 ], [ %87, %75 ]
  %78 = add nuw nsw <2 x i64> %77, <i64 2, i64 2>
  %79 = mul nuw nsw <2 x i64> %78, %74
  %80 = trunc <2 x i64> %79 to <2 x i32>
  %81 = add <2 x i32> %80, <i32 2, i32 2>
  %82 = urem <2 x i32> %81, <i32 1000, i32 1000>
  %83 = sitofp <2 x i32> %82 to <2 x double>
  %84 = fdiv <2 x double> %83, <double 5.000000e+03, double 5.000000e+03>
  %85 = getelementptr inbounds [1100 x double], ptr %8, i64 %72, i64 %76
  store <2 x double> %84, ptr %85, align 8, !tbaa !5
  %86 = add nuw i64 %76, 2
  %87 = add <2 x i64> %77, <i64 2, i64 2>
  %88 = icmp eq i64 %86, 1100
  br i1 %88, label %89, label %75, !llvm.loop !18

89:                                               ; preds = %75
  %90 = add nuw nsw i64 %72, 1
  %91 = icmp eq i64 %90, 1200
  br i1 %91, label %92, label %71, !llvm.loop !19

92:                                               ; preds = %89
  tail call void (...) @polybench_timer_start() #6
  br label %93

93:                                               ; preds = %117, %92
  %94 = phi i64 [ 0, %92 ], [ %118, %117 ]
  br label %95

95:                                               ; preds = %114, %93
  %96 = phi i64 [ 0, %93 ], [ %115, %114 ]
  %97 = getelementptr inbounds [900 x double], ptr %3, i64 %94, i64 %96
  store double 0.000000e+00, ptr %97, align 8, !tbaa !5
  br label %98

98:                                               ; preds = %98, %95
  %99 = phi i64 [ 0, %95 ], [ %112, %98 ]
  %100 = phi double [ 0.000000e+00, %95 ], [ %111, %98 ]
  %101 = getelementptr inbounds [1000 x double], ptr %4, i64 %94, i64 %99
  %102 = load double, ptr %101, align 8, !tbaa !5
  %103 = getelementptr inbounds [900 x double], ptr %5, i64 %99, i64 %96
  %104 = load double, ptr %103, align 8, !tbaa !5
  %105 = tail call double @llvm.fmuladd.f64(double %102, double %104, double %100)
  store double %105, ptr %97, align 8, !tbaa !5
  %106 = or i64 %99, 1
  %107 = getelementptr inbounds [1000 x double], ptr %4, i64 %94, i64 %106
  %108 = load double, ptr %107, align 8, !tbaa !5
  %109 = getelementptr inbounds [900 x double], ptr %5, i64 %106, i64 %96
  %110 = load double, ptr %109, align 8, !tbaa !5
  %111 = tail call double @llvm.fmuladd.f64(double %108, double %110, double %105)
  store double %111, ptr %97, align 8, !tbaa !5
  %112 = add nuw nsw i64 %99, 2
  %113 = icmp eq i64 %112, 1000
  br i1 %113, label %114, label %98, !llvm.loop !20

114:                                              ; preds = %98
  %115 = add nuw nsw i64 %96, 1
  %116 = icmp eq i64 %115, 900
  br i1 %116, label %117, label %95, !llvm.loop !21

117:                                              ; preds = %114
  %118 = add nuw nsw i64 %94, 1
  %119 = icmp eq i64 %118, 800
  br i1 %119, label %120, label %93, !llvm.loop !22

120:                                              ; preds = %117, %144
  %121 = phi i64 [ %145, %144 ], [ 0, %117 ]
  br label %122

122:                                              ; preds = %141, %120
  %123 = phi i64 [ 0, %120 ], [ %142, %141 ]
  %124 = getelementptr inbounds [1100 x double], ptr %6, i64 %121, i64 %123
  store double 0.000000e+00, ptr %124, align 8, !tbaa !5
  br label %125

125:                                              ; preds = %125, %122
  %126 = phi i64 [ 0, %122 ], [ %139, %125 ]
  %127 = phi double [ 0.000000e+00, %122 ], [ %138, %125 ]
  %128 = getelementptr inbounds [1200 x double], ptr %7, i64 %121, i64 %126
  %129 = load double, ptr %128, align 8, !tbaa !5
  %130 = getelementptr inbounds [1100 x double], ptr %8, i64 %126, i64 %123
  %131 = load double, ptr %130, align 8, !tbaa !5
  %132 = tail call double @llvm.fmuladd.f64(double %129, double %131, double %127)
  store double %132, ptr %124, align 8, !tbaa !5
  %133 = or i64 %126, 1
  %134 = getelementptr inbounds [1200 x double], ptr %7, i64 %121, i64 %133
  %135 = load double, ptr %134, align 8, !tbaa !5
  %136 = getelementptr inbounds [1100 x double], ptr %8, i64 %133, i64 %123
  %137 = load double, ptr %136, align 8, !tbaa !5
  %138 = tail call double @llvm.fmuladd.f64(double %135, double %137, double %132)
  store double %138, ptr %124, align 8, !tbaa !5
  %139 = add nuw nsw i64 %126, 2
  %140 = icmp eq i64 %139, 1200
  br i1 %140, label %141, label %125, !llvm.loop !23

141:                                              ; preds = %125
  %142 = add nuw nsw i64 %123, 1
  %143 = icmp eq i64 %142, 1100
  br i1 %143, label %144, label %122, !llvm.loop !24

144:                                              ; preds = %141
  %145 = add nuw nsw i64 %121, 1
  %146 = icmp eq i64 %145, 900
  br i1 %146, label %147, label %120, !llvm.loop !25

147:                                              ; preds = %144, %171
  %148 = phi i64 [ %172, %171 ], [ 0, %144 ]
  br label %149

149:                                              ; preds = %168, %147
  %150 = phi i64 [ 0, %147 ], [ %169, %168 ]
  %151 = getelementptr inbounds [1100 x double], ptr %9, i64 %148, i64 %150
  store double 0.000000e+00, ptr %151, align 8, !tbaa !5
  br label %152

152:                                              ; preds = %152, %149
  %153 = phi i64 [ 0, %149 ], [ %166, %152 ]
  %154 = phi double [ 0.000000e+00, %149 ], [ %165, %152 ]
  %155 = getelementptr inbounds [900 x double], ptr %3, i64 %148, i64 %153
  %156 = load double, ptr %155, align 8, !tbaa !5
  %157 = getelementptr inbounds [1100 x double], ptr %6, i64 %153, i64 %150
  %158 = load double, ptr %157, align 8, !tbaa !5
  %159 = tail call double @llvm.fmuladd.f64(double %156, double %158, double %154)
  store double %159, ptr %151, align 8, !tbaa !5
  %160 = or i64 %153, 1
  %161 = getelementptr inbounds [900 x double], ptr %3, i64 %148, i64 %160
  %162 = load double, ptr %161, align 8, !tbaa !5
  %163 = getelementptr inbounds [1100 x double], ptr %6, i64 %160, i64 %150
  %164 = load double, ptr %163, align 8, !tbaa !5
  %165 = tail call double @llvm.fmuladd.f64(double %162, double %164, double %159)
  store double %165, ptr %151, align 8, !tbaa !5
  %166 = add nuw nsw i64 %153, 2
  %167 = icmp eq i64 %166, 900
  br i1 %167, label %168, label %152, !llvm.loop !26

168:                                              ; preds = %152
  %169 = add nuw nsw i64 %150, 1
  %170 = icmp eq i64 %169, 1100
  br i1 %170, label %171, label %149, !llvm.loop !27

171:                                              ; preds = %168
  %172 = add nuw nsw i64 %148, 1
  %173 = icmp eq i64 %172, 800
  br i1 %173, label %174, label %147, !llvm.loop !28

174:                                              ; preds = %171
  tail call void (...) @polybench_timer_stop() #6
  tail call void (...) @polybench_timer_print() #6
  %175 = icmp sgt i32 %0, 42
  br i1 %175, label %176, label %212

176:                                              ; preds = %174
  %177 = load ptr, ptr %1, align 8, !tbaa !29
  %178 = load i8, ptr %177, align 1
  %179 = icmp eq i8 %178, 0
  br i1 %179, label %180, label %212

180:                                              ; preds = %176
  %181 = load ptr, ptr @stderr, align 8, !tbaa !29
  %182 = tail call i64 @fwrite(ptr nonnull @.str.1, i64 22, i64 1, ptr %181) #7
  %183 = load ptr, ptr @stderr, align 8, !tbaa !29
  %184 = tail call i32 (ptr, ptr, ...) @fprintf(ptr noundef %183, ptr noundef nonnull @.str.2, ptr noundef nonnull @.str.3) #7
  br label %185

185:                                              ; preds = %204, %180
  %186 = phi i64 [ 0, %180 ], [ %205, %204 ]
  %187 = mul nuw nsw i64 %186, 800
  br label %188

188:                                              ; preds = %197, %185
  %189 = phi i64 [ 0, %185 ], [ %202, %197 ]
  %190 = add nuw nsw i64 %189, %187
  %191 = trunc i64 %190 to i32
  %192 = urem i32 %191, 20
  %193 = icmp eq i32 %192, 0
  br i1 %193, label %194, label %197

194:                                              ; preds = %188
  %195 = load ptr, ptr @stderr, align 8, !tbaa !29
  %196 = tail call i32 @fputc(i32 10, ptr %195)
  br label %197

197:                                              ; preds = %194, %188
  %198 = load ptr, ptr @stderr, align 8, !tbaa !29
  %199 = getelementptr inbounds [1100 x double], ptr %9, i64 %186, i64 %189
  %200 = load double, ptr %199, align 8, !tbaa !5
  %201 = tail call i32 (ptr, ptr, ...) @fprintf(ptr noundef %198, ptr noundef nonnull @.str.5, double noundef %200) #7
  %202 = add nuw nsw i64 %189, 1
  %203 = icmp eq i64 %202, 1100
  br i1 %203, label %204, label %188, !llvm.loop !31

204:                                              ; preds = %197
  %205 = add nuw nsw i64 %186, 1
  %206 = icmp eq i64 %205, 800
  br i1 %206, label %207, label %185, !llvm.loop !32

207:                                              ; preds = %204
  %208 = load ptr, ptr @stderr, align 8, !tbaa !29
  %209 = tail call i32 (ptr, ptr, ...) @fprintf(ptr noundef %208, ptr noundef nonnull @.str.6, ptr noundef nonnull @.str.3) #7
  %210 = load ptr, ptr @stderr, align 8, !tbaa !29
  %211 = tail call i64 @fwrite(ptr nonnull @.str.7, i64 22, i64 1, ptr %210) #7
  br label %212

212:                                              ; preds = %207, %176, %174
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
