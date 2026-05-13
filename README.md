### <기술>
1. 보통 Single Image -> Panorama 생성 -> point cloud/3DGS -> inpaint/repair 순서로 이뤄짐
2. WonderWorld: 
* Single Image -> guided depth diffusion -> single view layer -> FLAGS(Surfels) 생성
* 키보드 입력 + LLM -> outpainting -> guided depth diffusion -> layer -> FLAGS
3. WonderWorld처럼 LLM에 의존한 영상 말고 추가로 이미지를 더 더해서...? 그냥 WonderWorld에서 outpainting하는 대신에 몇 장의 사진을 추가로 넣어도 될듯
-> 한 장의 사진으로 공간을 유추하고, 이동하면서 확장하고, 그 안에서 시뮬레이션 한다.

예) 긴급한 상황일 때 몇 장의 사진 촬영으로 바로 world model 설계가 가능해진다. 해당 공간에서 화재 확산 경로 시뮬레이션을 빠르게 진행
예) 

### <아이디어>
Implicit Latent World Model
예1) 가정 집 화재 발생 시 불길이 번지는 경로, 안전한 경로를 ghost 영상으로 보여줌 -> 건물 공조 시스템과 비슷할 수 있음
현실에서 하면 죽거나,망가지거나, 돈이 많이 드는 일을 시뮬레이션 해야함
공기청정기 센서 정보 활용?

### <기술 시나리오>
1. simge image to 3D
2. expansion by movement
3. sensor fusion + scene graph : 온도, 전력, 위치, 이력이라는 timeseries 데이터를 공간에 바인딩
4. world model simulation

### <센서>
센서의 위치를 3D 지도와 동기화. 센서가 없는 빈 공간은 world model이 주변 센서값으로 보간
과거의 패턴 - 현재의 상태 - 미래 시뮬레이션 추론 가능
감지 -> 분석 -> 결합 -> 시뮬레이션 -> 가이드
어디에 무엇이 언제 일어났고 어떻게 변할 것인가

### <시나리오>
world model + 3DGS + AI Glass 조합
'현재를 보고 미래를 예측하거나 과거를 재구성'
1. 시공간 지능형 비서 (Persistent Spatial Memory): 
* ai glass로 3DGS스캔해서 디지털 트윈을 업데이트.
* 공간과 객체를 구분.
* ai glass로 물건 잃어버린걸 투시뷰로 정확히 보여줌.

2. 가상 시뮬레이션을 통한 미래 예측
* 자기회귀적으로 수 초 뒤의 미래를 시뮬레이션
* 스포츠/취미 분야
* 아이가 뒤따라나오는 안전...

3. 상호작용적 리허설
* 현실을 3DGS로 복제하고 world model로 상호작용
* 가구


