; ModuleID = '/home/jeevan/polybench/polybench-c-4.2.1-beta/linear-algebra/kernels/bicg/bicg.c'
source_filename = "/home/jeevan/polybench/polybench-c-4.2.1-beta/linear-algebra/kernels/bicg/bicg.c"
target datalayout = "e-m:e-p270:32:32-p271:32:32-p272:64:64-i64:64-f80:128-n8:16:32:64-S128"
target triple = "x86_64-conda-linux-gnu"

@stderr = external local_unnamed_addr global ptr, align 8
@.str.1 = private unnamed_addr constant [23 x i8] c"==BEGIN DUMP_ARRAYS==\0A\00", align 1
@.str.2 = private unnamed_addr constant [15 x i8] c"begin dump: %s\00", align 1
@.str.3 = private unnamed_addr constant [2 x i8] c"s\00", align 1
@.str.5 = private unnamed_addr constant [8 x i8] c"%0.2lf \00", align 1
@.str.6 = private unnamed_addr constant [17 x i8] c"\0Aend   dump: %s\0A\00", align 1
@.str.7 = private unnamed_addr constant [2 x i8] c"q\00", align 1
@.str.8 = private unnamed_addr constant [23 x i8] c"==END   DUMP_ARRAYS==\0A\00", align 1

; Function Attrs: nounwind uwtable
define dso_local i32 @main(i32 noundef %0, ptr nocapture noundef readonly %1) local_unnamed_addr #0 {
  %3 = tail call ptr @polybench_alloc_data(i64 noundef 3990000, i32 noundef 8) #7
  %4 = tail call ptr @polybench_alloc_data(i64 noundef 1900, i32 noundef 8) #7
  %5 = tail call ptr @polybench_alloc_data(i64 noundef 2100, i32 noundef 8) #7
  %6 = tail call ptr @polybench_alloc_data(i64 noundef 1900, i32 noundef 8) #7
  %7 = tail call ptr @polybench_alloc_data(i64 noundef 2100, i32 noundef 8) #7
  %8 = getelementptr double, ptr %6, i64 -3
  br label %9

9:                                                ; preds = %9, %2
  %10 = phi i64 [ 0, %2 ], [ %34, %9 ]
  %11 = phi <2 x i32> [ <i32 0, i32 4>, %2 ], [ %35, %9 ]
  %12 = shl i64 %10, 2
  %13 = sitofp <2 x i32> %11 to <2 x double>
  %14 = fdiv <2 x double> %13, <double 1.900000e+03, double 1.900000e+03>
  %15 = insertelement <2 x i64> poison, i64 %12, i64 0
  %16 = shufflevector <2 x i64> %15, <2 x i64> poison, <2 x i32> zeroinitializer
  %17 = trunc <2 x i64> %16 to <2 x i32>
  %18 = or <2 x i32> %17, <i32 1, i32 5>
  %19 = sitofp <2 x i32> %18 to <2 x double>
  %20 = fdiv <2 x double> %19, <double 1.900000e+03, double 1.900000e+03>
  %21 = trunc <2 x i64> %16 to <2 x i32>
  %22 = or <2 x i32> %21, <i32 2, i32 6>
  %23 = sitofp <2 x i32> %22 to <2 x double>
  %24 = fdiv <2 x double> %23, <double 1.900000e+03, double 1.900000e+03>
  %25 = or <2 x i64> %16, <i64 3, i64 7>
  %26 = trunc <2 x i64> %25 to <2 x i32>
  %27 = sitofp <2 x i32> %26 to <2 x double>
  %28 = fdiv <2 x double> %27, <double 1.900000e+03, double 1.900000e+03>
  %29 = extractelement <2 x i64> %25, i64 0
  %30 = getelementptr double, ptr %8, i64 %29
  %31 = shufflevector <2 x double> %14, <2 x double> %20, <4 x i32> <i32 0, i32 1, i32 2, i32 3>
  %32 = shufflevector <2 x double> %24, <2 x double> %28, <4 x i32> <i32 0, i32 1, i32 2, i32 3>
  %33 = shufflevector <4 x double> %31, <4 x double> %32, <8 x i32> <i32 0, i32 2, i32 4, i32 6, i32 1, i32 3, i32 5, i32 7>
  store <8 x double> %33, ptr %30, align 8, !tbaa !5
  %34 = add nuw i64 %10, 2
  %35 = add <2 x i32> %11, <i32 8, i32 8>
  %36 = icmp eq i64 %34, 474
  br i1 %36, label %37, label %9, !llvm.loop !9

37:                                               ; preds = %9
  %38 = getelementptr inbounds double, ptr %6, i64 1896
  store <2 x double> <double 0x3FEFEEC0F172CBB9, double 0x3FEFF310B51618CB>, ptr %38, align 8, !tbaa !5
  %39 = getelementptr inbounds double, ptr %6, i64 1898
  store <2 x double> <double 0x3FEFF76078B965DC, double 0x3FEFFBB03C5CB2EE>, ptr %39, align 8, !tbaa !5
  %40 = getelementptr double, ptr %3, i64 -3
  br label %41

41:                                               ; preds = %37, %87
  %42 = phi i64 [ %112, %87 ], [ 0, %37 ]
  %43 = trunc i64 %42 to i32
  %44 = sitofp i32 %43 to double
  %45 = fdiv double %44, 2.100000e+03
  %46 = getelementptr inbounds double, ptr %7, i64 %42
  store double %45, ptr %46, align 8, !tbaa !5
  %47 = insertelement <2 x i64> poison, i64 %42, i64 0
  %48 = shufflevector <2 x i64> %47, <2 x i64> poison, <2 x i32> zeroinitializer
  br label %49

49:                                               ; preds = %49, %41
  %50 = phi i64 [ 0, %41 ], [ %84, %49 ]
  %51 = phi <2 x i64> [ <i64 0, i64 4>, %41 ], [ %85, %49 ]
  %52 = shl i64 %50, 2
  %53 = insertelement <2 x i64> poison, i64 %52, i64 0
  %54 = shufflevector <2 x i64> %53, <2 x i64> poison, <2 x i32> zeroinitializer
  %55 = or <2 x i64> %54, <i64 1, i64 5>
  %56 = mul nuw nsw <2 x i64> %55, %48
  %57 = trunc <2 x i64> %56 to <2 x i32>
  %58 = urem <2 x i32> %57, <i32 2100, i32 2100>
  %59 = sitofp <2 x i32> %58 to <2 x double>
  %60 = fdiv <2 x double> %59, <double 2.100000e+03, double 2.100000e+03>
  %61 = or <2 x i64> %54, <i64 2, i64 6>
  %62 = mul nuw nsw <2 x i64> %61, %48
  %63 = trunc <2 x i64> %62 to <2 x i32>
  %64 = urem <2 x i32> %63, <i32 2100, i32 2100>
  %65 = sitofp <2 x i32> %64 to <2 x double>
  %66 = fdiv <2 x double> %65, <double 2.100000e+03, double 2.100000e+03>
  %67 = or <2 x i64> %54, <i64 3, i64 7>
  %68 = mul nuw nsw <2 x i64> %67, %48
  %69 = trunc <2 x i64> %68 to <2 x i32>
  %70 = urem <2 x i32> %69, <i32 2100, i32 2100>
  %71 = sitofp <2 x i32> %70 to <2 x double>
  %72 = fdiv <2 x double> %71, <double 2.100000e+03, double 2.100000e+03>
  %73 = add nuw nsw <2 x i64> %51, <i64 4, i64 4>
  %74 = mul nuw nsw <2 x i64> %73, %48
  %75 = trunc <2 x i64> %74 to <2 x i32>
  %76 = urem <2 x i32> %75, <i32 2100, i32 2100>
  %77 = sitofp <2 x i32> %76 to <2 x double>
  %78 = fdiv <2 x double> %77, <double 2.100000e+03, double 2.100000e+03>
  %79 = extractelement <2 x i64> %67, i64 0
  %80 = getelementptr [1900 x double], ptr %40, i64 %42, i64 %79
  %81 = shufflevector <2 x double> %60, <2 x double> %66, <4 x i32> <i32 0, i32 1, i32 2, i32 3>
  %82 = shufflevector <2 x double> %72, <2 x double> %78, <4 x i32> <i32 0, i32 1, i32 2, i32 3>
  %83 = shufflevector <4 x double> %81, <4 x double> %82, <8 x i32> <i32 0, i32 2, i32 4, i32 6, i32 1, i32 3, i32 5, i32 7>
  store <8 x double> %83, ptr %80, align 8, !tbaa !5
  %84 = add nuw i64 %50, 2
  %85 = add <2 x i64> %51, <i64 8, i64 8>
  %86 = icmp eq i64 %84, 474
  br i1 %86, label %87, label %49, !llvm.loop !13

87:                                               ; preds = %49
  %88 = trunc i64 %42 to i32
  %89 = mul i32 %88, 1897
  %90 = urem i32 %89, 2100
  %91 = sitofp i32 %90 to double
  %92 = fdiv double %91, 2.100000e+03
  %93 = getelementptr inbounds [1900 x double], ptr %3, i64 %42, i64 1896
  store double %92, ptr %93, align 8, !tbaa !5
  %94 = trunc i64 %42 to i32
  %95 = mul i32 %94, 1898
  %96 = urem i32 %95, 2100
  %97 = sitofp i32 %96 to double
  %98 = fdiv double %97, 2.100000e+03
  %99 = getelementptr inbounds [1900 x double], ptr %3, i64 %42, i64 1897
  store double %98, ptr %99, align 8, !tbaa !5
  %100 = trunc i64 %42 to i32
  %101 = mul i32 %100, 1899
  %102 = urem i32 %101, 2100
  %103 = sitofp i32 %102 to double
  %104 = fdiv double %103, 2.100000e+03
  %105 = getelementptr inbounds [1900 x double], ptr %3, i64 %42, i64 1898
  store double %104, ptr %105, align 8, !tbaa !5
  %106 = trunc i64 %42 to i32
  %107 = mul i32 %106, 1900
  %108 = urem i32 %107, 2100
  %109 = sitofp i32 %108 to double
  %110 = fdiv double %109, 2.100000e+03
  %111 = getelementptr inbounds [1900 x double], ptr %3, i64 %42, i64 1899
  store double %110, ptr %111, align 8, !tbaa !5
  %112 = add nuw nsw i64 %42, 1
  %113 = icmp eq i64 %112, 2100
  br i1 %113, label %114, label %41, !llvm.loop !14

114:                                              ; preds = %87
  tail call void (...) @polybench_timer_start() #7
  tail call void @llvm.memset.p0.i64(ptr noundef nonnull align 8 dereferenceable(15200) %4, i8 0, i64 15200, i1 false), !tbaa !5
  br label %115

115:                                              ; preds = %114, %134
  %116 = phi i64 [ %135, %134 ], [ 0, %114 ]
  %117 = getelementptr inbounds double, ptr %5, i64 %116
  store double 0.000000e+00, ptr %117, align 8, !tbaa !5
  %118 = getelementptr inbounds double, ptr %7, i64 %116
  br label %119

119:                                              ; preds = %119, %115
  %120 = phi i64 [ 0, %115 ], [ %132, %119 ]
  %121 = getelementptr inbounds double, ptr %4, i64 %120
  %122 = load double, ptr %121, align 8, !tbaa !5
  %123 = load double, ptr %118, align 8, !tbaa !5
  %124 = getelementptr inbounds [1900 x double], ptr %3, i64 %116, i64 %120
  %125 = load double, ptr %124, align 8, !tbaa !5
  %126 = tail call double @llvm.fmuladd.f64(double %123, double %125, double %122)
  store double %126, ptr %121, align 8, !tbaa !5
  %127 = load double, ptr %117, align 8, !tbaa !5
  %128 = load double, ptr %124, align 8, !tbaa !5
  %129 = getelementptr inbounds double, ptr %6, i64 %120
  %130 = load double, ptr %129, align 8, !tbaa !5
  %131 = tail call double @llvm.fmuladd.f64(double %128, double %130, double %127)
  store double %131, ptr %117, align 8, !tbaa !5
  %132 = add nuw nsw i64 %120, 1
  %133 = icmp eq i64 %132, 1900
  br i1 %133, label %134, label %119, !llvm.loop !15

134:                                              ; preds = %119
  %135 = add nuw nsw i64 %116, 1
  %136 = icmp eq i64 %135, 2100
  br i1 %136, label %137, label %115, !llvm.loop !16

137:                                              ; preds = %134
  tail call void (...) @polybench_timer_stop() #7
  tail call void (...) @polybench_timer_print() #7
  %138 = icmp sgt i32 %0, 42
  br i1 %138, label %139, label %218

139:                                              ; preds = %137
  %140 = load ptr, ptr %1, align 8, !tbaa !17
  %141 = load i8, ptr %140, align 1
  %142 = icmp eq i8 %141, 0
  br i1 %142, label %143, label %218

143:                                              ; preds = %139
  %144 = load ptr, ptr @stderr, align 8, !tbaa !17
  %145 = tail call i64 @fwrite(ptr nonnull @.str.1, i64 22, i64 1, ptr %144) #8
  %146 = load ptr, ptr @stderr, align 8, !tbaa !17
  %147 = tail call i32 (ptr, ptr, ...) @fprintf(ptr noundef %146, ptr noundef nonnull @.str.2, ptr noundef nonnull @.str.3) #8
  br label %148

148:                                              ; preds = %156, %143
  %149 = phi i64 [ 0, %143 ], [ %176, %156 ]
  %150 = trunc i64 %149 to i16
  %151 = urem i16 %150, 20
  %152 = icmp eq i16 %151, 0
  br i1 %152, label %153, label %156

153:                                              ; preds = %148
  %154 = load ptr, ptr @stderr, align 8, !tbaa !17
  %155 = tail call i32 @fputc(i32 10, ptr %154)
  br label %156

156:                                              ; preds = %153, %148
  %157 = load ptr, ptr @stderr, align 8, !tbaa !17
  %158 = getelementptr inbounds double, ptr %4, i64 %149
  %159 = load double, ptr %158, align 8, !tbaa !5
  %160 = tail call i32 (ptr, ptr, ...) @fprintf(ptr noundef %157, ptr noundef nonnull @.str.5, double noundef %159) #8
  %161 = or i64 %149, 1
  %162 = load ptr, ptr @stderr, align 8, !tbaa !17
  %163 = getelementptr inbounds double, ptr %4, i64 %161
  %164 = load double, ptr %163, align 8, !tbaa !5
  %165 = tail call i32 (ptr, ptr, ...) @fprintf(ptr noundef %162, ptr noundef nonnull @.str.5, double noundef %164) #8
  %166 = or i64 %149, 2
  %167 = load ptr, ptr @stderr, align 8, !tbaa !17
  %168 = getelementptr inbounds double, ptr %4, i64 %166
  %169 = load double, ptr %168, align 8, !tbaa !5
  %170 = tail call i32 (ptr, ptr, ...) @fprintf(ptr noundef %167, ptr noundef nonnull @.str.5, double noundef %169) #8
  %171 = or i64 %149, 3
  %172 = load ptr, ptr @stderr, align 8, !tbaa !17
  %173 = getelementptr inbounds double, ptr %4, i64 %171
  %174 = load double, ptr %173, align 8, !tbaa !5
  %175 = tail call i32 (ptr, ptr, ...) @fprintf(ptr noundef %172, ptr noundef nonnull @.str.5, double noundef %174) #8
  %176 = add nuw nsw i64 %149, 4
  %177 = icmp ult i64 %149, 1896
  br i1 %177, label %148, label %178, !llvm.loop !19

178:                                              ; preds = %156
  %179 = load ptr, ptr @stderr, align 8, !tbaa !17
  %180 = tail call i32 (ptr, ptr, ...) @fprintf(ptr noundef %179, ptr noundef nonnull @.str.6, ptr noundef nonnull @.str.3) #8
  %181 = load ptr, ptr @stderr, align 8, !tbaa !17
  %182 = tail call i32 (ptr, ptr, ...) @fprintf(ptr noundef %181, ptr noundef nonnull @.str.2, ptr noundef nonnull @.str.7) #8
  br label %183

183:                                              ; preds = %191, %178
  %184 = phi i64 [ 0, %178 ], [ %211, %191 ]
  %185 = trunc i64 %184 to i16
  %186 = urem i16 %185, 20
  %187 = icmp eq i16 %186, 0
  br i1 %187, label %188, label %191

188:                                              ; preds = %183
  %189 = load ptr, ptr @stderr, align 8, !tbaa !17
  %190 = tail call i32 @fputc(i32 10, ptr %189)
  br label %191

191:                                              ; preds = %188, %183
  %192 = load ptr, ptr @stderr, align 8, !tbaa !17
  %193 = getelementptr inbounds double, ptr %5, i64 %184
  %194 = load double, ptr %193, align 8, !tbaa !5
  %195 = tail call i32 (ptr, ptr, ...) @fprintf(ptr noundef %192, ptr noundef nonnull @.str.5, double noundef %194) #8
  %196 = or i64 %184, 1
  %197 = load ptr, ptr @stderr, align 8, !tbaa !17
  %198 = getelementptr inbounds double, ptr %5, i64 %196
  %199 = load double, ptr %198, align 8, !tbaa !5
  %200 = tail call i32 (ptr, ptr, ...) @fprintf(ptr noundef %197, ptr noundef nonnull @.str.5, double noundef %199) #8
  %201 = or i64 %184, 2
  %202 = load ptr, ptr @stderr, align 8, !tbaa !17
  %203 = getelementptr inbounds double, ptr %5, i64 %201
  %204 = load double, ptr %203, align 8, !tbaa !5
  %205 = tail call i32 (ptr, ptr, ...) @fprintf(ptr noundef %202, ptr noundef nonnull @.str.5, double noundef %204) #8
  %206 = or i64 %184, 3
  %207 = load ptr, ptr @stderr, align 8, !tbaa !17
  %208 = getelementptr inbounds double, ptr %5, i64 %206
  %209 = load double, ptr %208, align 8, !tbaa !5
  %210 = tail call i32 (ptr, ptr, ...) @fprintf(ptr noundef %207, ptr noundef nonnull @.str.5, double noundef %209) #8
  %211 = add nuw nsw i64 %184, 4
  %212 = icmp ult i64 %184, 2096
  br i1 %212, label %183, label %213, !llvm.loop !20

213:                                              ; preds = %191
  %214 = load ptr, ptr @stderr, align 8, !tbaa !17
  %215 = tail call i32 (ptr, ptr, ...) @fprintf(ptr noundef %214, ptr noundef nonnull @.str.6, ptr noundef nonnull @.str.7) #8
  %216 = load ptr, ptr @stderr, align 8, !tbaa !17
  %217 = tail call i64 @fwrite(ptr nonnull @.str.8, i64 22, i64 1, ptr %216) #8
  br label %218

218:                                              ; preds = %213, %139, %137
  tail call void @free(ptr noundef %3) #7
  tail call void @free(ptr noundef %4) #7
  tail call void @free(ptr noundef nonnull %5) #7
  tail call void @free(ptr noundef %6) #7
  tail call void @free(ptr noundef %7) #7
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

attributes #0 = { nounwind uwtable "min-legal-vector-width"="0" "no-trapping-math"="true" "stack-protector-buffer-size"="8" "target-cpu"="x86-64" "target-features"="+cmov,+cx8,+fxsr,+mmx,+sse,+sse2,+x87" "tune-cpu"="generic" }
attributes #1 = { "no-trapping-math"="true" "stack-protector-buffer-size"="8" "target-cpu"="x86-64" "target-features"="+cmov,+cx8,+fxsr,+mmx,+sse,+sse2,+x87" "tune-cpu"="generic" }
attributes #2 = { mustprogress nounwind willreturn allockind("free") memory(argmem: readwrite, inaccessiblemem: readwrite) "alloc-family"="malloc" "no-trapping-math"="true" "stack-protector-buffer-size"="8" "target-cpu"="x86-64" "target-features"="+cmov,+cx8,+fxsr,+mmx,+sse,+sse2,+x87" "tune-cpu"="generic" }
attributes #3 = { mustprogress nocallback nofree nosync nounwind speculatable willreturn memory(none) }
attributes #4 = { nofree nounwind "no-trapping-math"="true" "stack-protector-buffer-size"="8" "target-cpu"="x86-64" "target-features"="+cmov,+cx8,+fxsr,+mmx,+sse,+sse2,+x87" "tune-cpu"="generic" }
attributes #5 = { nofree nounwind }
attributes #6 = { nocallback nofree nounwind willreturn memory(argmem: write) }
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
!13 = distinct !{!13, !10, !11, !12}
!14 = distinct !{!14, !10}
!15 = distinct !{!15, !10}
!16 = distinct !{!16, !10}
!17 = !{!18, !18, i64 0}
!18 = !{!"any pointer", !7, i64 0}
!19 = distinct !{!19, !10}
!20 = distinct !{!20, !10}
