# encoding: UTF-8
# 모바일 앱 "파일 저장"으로 만든 vrz-mobile-project.json 을 SketchUp 에서 불러와 장을 생성한다.
#
# 사용법 (SketchUp 2024, 플러그인 vrz_lower_cabinet_step_final_v140 이 로드된 상태):
#   1) Window → Ruby Console 에서 아래 한 줄 실행
#      load 'd:/박재언/vrz-kitchen-mobile/tools/import_mobile_project.rb'
#   2) 파일 선택 창에서 vrz-mobile-project.json 선택
#
# 동작
#   - 하부수납장(lower_storage): 모바일에서 정한 위치(position_mm)와 회전(rotation_deg)을 적용해 한 번에 생성한다.
#   - 싱크대장(sink_base): PC 의 create_sink_cabinet 은 배치 도구를 열기 때문에, 생성 후 배치 도구로 위치를 정한다.
# 한계 / 검증 필요
#   - 위치 기준점(장 원점 = position_mm)과 회전 방향은 아직 SketchUp 에서 확인하지 않은 가정이다.
#     어긋나면 ORIGIN_OFFSET_MM / ROTATION_SIGN 을 조정한다.
#   - mirrored(좌우 반전) 는 아직 적용하지 않는다.

require 'json'

module VRZMobileProjectImport
  KIND_MAP = { 'sink_base' => :sink, 'lower_storage' => :lower }.freeze
  # 가정값: 장 원점을 position_mm 에서 보정하는 오프셋 [x, y] (mm), 회전 부호 (1 또는 -1)
  ORIGIN_OFFSET_MM = [0.0, 0.0].freeze
  ROTATION_SIGN = 1

  module_function

  def run
    path = UI.openpanel('모바일 프로젝트 파일 선택', '', 'JSON 파일|*.json||')
    return unless path

    project = JSON.parse(File.read(path, encoding: 'UTF-8'))
    unless project['schema_version'].to_i == 2 && project['modules'].is_a?(Array)
      return UI.messagebox('모바일 앱에서 저장한 프로젝트 파일(vrz-mobile-project.json)이 아닙니다.')
    end

    lib = VRZ::LowerCabinetStepFinal
    jobs = project['modules'].select { |m| KIND_MAP.key?(m['kind'].to_s) }
    skipped = project['modules'].size - jobs.size
    return UI.messagebox('가져올 싱크대장/하부수납장이 없습니다.') if jobs.empty?
    return unless lib.trial_action_allowed?

    lowers = jobs.select { |m| KIND_MAP[m['kind'].to_s] == :lower }
    sinks = jobs.select { |m| KIND_MAP[m['kind'].to_s] == :sink }
    created = import_lowers(lib, lowers) + import_sinks(lib, sinks)

    UI.messagebox("가져오기 완료: #{created}개 생성 (종류가 달라 건너뜀 #{skipped}개)")
  rescue StandardError => e
    UI.messagebox("가져오기 실패: #{e.message}")
  end

  def build_params(lib, m, category, label)
    inputs = m['vrz_inputs']
    unless inputs.is_a?(Hash)
      UI.messagebox("#{label}: 입력값이 없어 건너뜁니다.")
      return [nil, nil]
    end
    raw = JSON.generate(inputs)
    params = lib.parse_common_data_json(raw, error_label: label, category: category)
    return [nil, nil] unless params
    return [nil, nil] unless lib.guard_mw_drawer_layout_before_create(params)
    [params, raw]
  end

  # 하부수납장: 한 번의 작업(operation)으로 묶어 위치를 적용한다.
  def import_lowers(lib, modules)
    return 0 if modules.empty?
    model = Sketchup.active_model
    count = 0
    model.start_operation('VRZ 모바일 하부수납장 가져오기', true)
    begin
      modules.each_with_index do |m, idx|
        params, raw = build_params(lib, m, :storage, "하부수납장 #{idx + 1}")
        next unless params
        ci = lib.create_lower_storage_cabinet(params, source_json: raw,
                                              start_placement: false, manage_operation: false)
        next unless ci&.valid?
        ci.make_unique if ci.respond_to?(:make_unique)
        apply_placement(ci, m)
        count += 1
      end
      model.commit_operation
    rescue StandardError
      model.abort_operation
      raise
    end
    count
  end

  # 싱크대장: create_sink_cabinet 이 내부에서 작업을 열고 배치 도구를 시작한다.
  def import_sinks(lib, modules)
    count = 0
    modules.each_with_index do |m, idx|
      params, raw = build_params(lib, m, :sink, "싱크대장 #{idx + 1}")
      next unless params
      lib.create_sink_cabinet(params, source_json: raw)
      count += 1
    end
    count
  end

  def apply_placement(ci, m)
    pos = m['position_mm']
    rot = m['rotation_deg'].to_f
    return unless pos.is_a?(Array) && pos.size >= 2
    x = pos[0].to_f + ORIGIN_OFFSET_MM[0]
    y = pos[1].to_f + ORIGIN_OFFSET_MM[1]
    z_axis = Geom::Vector3d.new(0, 0, 1)
    ci.transformation = Geom::Transformation.translation([x.mm, y.mm, 0]) *
                        Geom::Transformation.rotation(Geom::Point3d.new(0, 0, 0), z_axis, (ROTATION_SIGN * rot).degrees)
  end
end

VRZMobileProjectImport.run
