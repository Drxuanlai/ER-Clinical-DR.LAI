"""Vietnamese point-level aid for NIH Stroke Scale; not a substitute for official training."""
# Options are brief summaries of NINDS NIHSS scoring. UN is never a numeric zero.
NIHSS_GUIDE = {
 '1a': ('Đánh giá mức độ tỉnh táo và đáp ứng với kích thích.', ['Tỉnh, đáp ứng nhanh.', 'Không hoàn toàn tỉnh nhưng đáp ứng với kích thích nhẹ.', 'Cần kích thích lặp lại/mạnh để đáp ứng.', 'Chỉ có phản xạ hoặc hoàn toàn không đáp ứng.']),
 '1b': ('Hỏi THÁNG hiện tại và TUỔI; chấm câu trả lời đầu tiên, không gợi ý.', ['Đúng cả 2 câu.', 'Đúng 1 câu.', 'Sai cả 2 câu.']),
 '1c': ('Yêu cầu mở/nhắm mắt và nắm/mở bàn tay (thích ứng khi không thể dùng tay).', ['Thực hiện đúng cả 2 lệnh.', 'Đúng 1 lệnh.', 'Không thực hiện đúng lệnh nào.']),
 '2': ('Đánh giá vận nhãn ngang, chú ý liệt nhìn liên hợp.', ['Vận nhãn bình thường.', 'Liệt nhìn một phần, không có lệch mắt cưỡng bức.', 'Lệch mắt cưỡng bức hoặc liệt nhìn toàn bộ không khắc phục được.']),
 '3': ('Đối chiếu thị trường hai bên bằng đếm ngón hoặc đe dọa thị giác.', ['Không mất thị trường.', 'Bán manh một phần.', 'Bán manh hoàn toàn.', 'Mất thị trường hai bên, bao gồm mù vỏ não.']),
 '4': ('Yêu cầu nhe răng, nhắm mắt, nhướng mày; đánh giá bất đối xứng nét mặt.', ['Cử động mặt đối xứng.', 'Liệt nhẹ, rãnh mũi má phẳng hoặc cười bất đối xứng.', 'Liệt một phần rõ vùng mặt dưới.', 'Liệt hoàn toàn một hoặc cả hai bên mặt.']),
 '5a': ('Tay trái: giữ tay 10 giây, 90° nếu ngồi hoặc 45° nếu nằm.', ['Giữ 10 giây không rơi.', 'Rơi trước 10 giây nhưng chưa chạm giường.', 'Có cố gắng chống trọng lực, không giữ được tư thế.', 'Không có vận động chống trọng lực.', 'Không cử động.']),
 '5b': ('Tay phải: giữ tay 10 giây, 90° nếu ngồi hoặc 45° nếu nằm.', ['Giữ 10 giây không rơi.', 'Rơi trước 10 giây nhưng chưa chạm giường.', 'Có cố gắng chống trọng lực, không giữ được tư thế.', 'Không có vận động chống trọng lực.', 'Không cử động.']),
 '6a': ('Chân trái: tư thế nằm, nâng 30° trong 5 giây.', ['Giữ 5 giây không rơi.', 'Rơi trước 5 giây nhưng chưa chạm giường.', 'Có cố gắng chống trọng lực nhưng rơi chạm giường.', 'Không có vận động chống trọng lực.', 'Không cử động.']),
 '6b': ('Chân phải: tư thế nằm, nâng 30° trong 5 giây.', ['Giữ 5 giây không rơi.', 'Rơi trước 5 giây nhưng chưa chạm giường.', 'Có cố gắng chống trọng lực nhưng rơi chạm giường.', 'Không có vận động chống trọng lực.', 'Không cử động.']),
 '7': ('Nghiệm pháp ngón tay–mũi, gót–gối; chỉ chấm thất điều vượt quá mức giải thích bởi yếu cơ.', ['Không có thất điều.', 'Thất điều ở một chi.', 'Thất điều ở hai chi.']),
 '8': ('So sánh cảm giác đau/kim châm hai bên ở mặt, tay, chân, thân.', ['Cảm giác bình thường.', 'Giảm cảm giác nhẹ hoặc vừa.', 'Mất cảm giác nặng hoặc hoàn toàn.']),
 '9': ('Đánh giá ngôn ngữ bằng mô tả tranh, gọi tên và đọc theo bộ mẫu chuẩn.', ['Không thất ngôn.', 'Thất ngôn nhẹ–vừa: vẫn giao tiếp được.', 'Thất ngôn nặng: giao tiếp rất hạn chế.', 'Câm hoặc thất ngôn toàn bộ.']),
 '10': ('Đánh giá mức rõ của phát âm qua đọc/nói; phân biệt khó nói với thất ngôn.', ['Phát âm rõ.', 'Nói khó nhẹ–vừa nhưng vẫn có thể hiểu.', 'Nói khó nặng, không hiểu được hoặc vô ngôn do rối loạn phát âm.']),
 '11': ('Kích thích đồng thời hai bên để đánh giá extinction, bỏ quên.', ['Không bỏ quên.', 'Bỏ quên hoặc extinction một phương thức.', 'Bỏ quên nặng hoặc nhiều phương thức.']),
}
# Per official NIHSS special recording rules. Do not treat UN as 0 or return a sum.
UN_OPTIONS = {'5a':'Cắt cụt hoặc dính khớp vai trái', '5b':'Cắt cụt hoặc dính khớp vai phải',
              '6a':'Cắt cụt hoặc dính khớp háng trái', '6b':'Cắt cụt hoặc dính khớp háng phải',
              '7':'Cắt cụt hoặc dính khớp khiến không thể kiểm tra',
              '10':'Đặt nội khí quản / trở ngại cơ học không thể đánh giá phát âm'}


def nihss_options(key):
    _, labels = NIHSS_GUIDE[key]
    return [(str(i), f'{i} — {label}') for i, label in enumerate(labels)]
